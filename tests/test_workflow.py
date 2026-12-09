"""Behavior checks for artifacts and stage order; no model calls or real reviews."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/review.py"
spec = importlib.util.spec_from_file_location("review", SCRIPT)
review = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review)
FIXTURE = ("Synthetic workflow fixture. This is not a scientific review. "
           "It contains no judgment about a real manuscript and exists only "
           "to exercise file integrity, stage order and output assembly. ") * 2


class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.pdf = self.root / "input.pdf"
        doc = pymupdf.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Synthetic manuscript for workflow tests.")
        doc.save(self.pdf)
        doc.close()
        self.run = self.root / "run"
        self.call("prepare", self.pdf, self.run)

    def tearDown(self):
        self.temp.cleanup()

    def call(self, *args, ok=True):
        result = subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                                capture_output=True, text=True)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout)
        return result

    def complete_reviewers(self, roles=(1, 2, 3)):
        for role in roles:
            folder = self.run / f"packets/reviewer_{role}"
            (folder / "review.md").write_text(f"# Synthetic R{role}\n\n" + FIXTURE)
            (folder / "execution.json").write_text(json.dumps({
                "reviewer_id": role, "fresh_context": True,
                "other_reviews_seen": False, "provider": "test_fixture", "model": None}))

    def complete_audit(self):
        self.complete_reviewers()
        self.call("freeze", self.run)
        self.call("audit-packet", self.run)
        (self.run / "audit/audit.md").write_text("# Synthetic audit\n\n" + FIXTURE)
        self.call("synthesis-packet", self.run)
        (self.run / "synthesis/synthesis.md").write_text("# Synthetic synthesis\n\n" + FIXTURE)

    def test_complete_pipeline_preserves_reviews(self):
        self.complete_audit()
        self.call("assemble", self.run)
        self.call("check", self.run)
        report = (self.run / "output/parecer.md").read_text()
        for role in (1, 2, 3):
            frozen = (self.run / f"frozen/reviewer_{role}.md").read_text().strip()
            self.assertIn(frozen, report)
            self.assertEqual(review.sha(self.run / f"packets/reviewer_{role}/source/manuscript.pdf"),
                             review.sha(self.pdf))
        self.assertLess(report.index("Synthetic synthesis"), report.index("Synthetic audit"))

    def test_missing_third_review_blocks_freeze(self):
        self.complete_reviewers(roles=(1, 2))
        self.call("freeze", self.run, ok=False)
        self.assertFalse((self.run / "frozen").exists())

    def test_changed_input_blocks_freeze(self):
        self.complete_reviewers()
        (self.run / "packets/reviewer_2/source/manuscript.txt").write_text("Altered input")
        result = self.call("freeze", self.run, ok=False)
        self.assertIn("changed file", result.stderr)

    def test_changed_frozen_review_blocks_later_stages(self):
        self.complete_reviewers()
        self.call("freeze", self.run)
        (self.run / "frozen/reviewer_1.md").write_text("Altered review")
        self.call("audit-packet", self.run, ok=False)

    def test_changed_audit_after_synthesis_blocks_assembly(self):
        self.complete_audit()
        with (self.run / "audit/audit.md").open("a") as stream:
            stream.write("\nA later change that was not seen by the synthesis.")
        result = self.call("assemble", self.run, ok=False)
        self.assertIn("Audit changed", result.stderr)

    def test_existing_run_is_not_overwritten(self):
        digest = review.sha(self.run / "run.json")
        self.call("prepare", self.pdf, self.run, ok=False)
        self.assertEqual(digest, review.sha(self.run / "run.json"))

    def make_config(self, count, emphases=None):
        config = json.loads((ROOT / "config/ieee-general.json").read_text(encoding="utf-8"))
        config["reviewer_count"] = count
        config["reviewer_emphases"] = emphases or {
            str(role): f"Ênfase sintética {role}." for role in range(1, count + 1)}
        path = self.root / f"config_{count}.json"
        path.write_text(json.dumps(config, ensure_ascii=False), encoding="utf-8")
        return path

    def test_five_reviewers_full_pipeline(self):
        run = self.root / "run5"
        self.call("prepare", self.pdf, run, "--config", self.make_config(5))
        roles = (1, 2, 3, 4, 5)
        for role in roles:
            start = (run / f"packets/reviewer_{role}/START_HERE.md").read_text(encoding="utf-8")
            self.assertIn(f"Ênfase sintética {role}.", start)
        self.assertFalse((run / "packets/reviewer_6").exists())
        self.run = run
        self.complete_reviewers(roles=(1, 2, 3, 4))
        self.call("freeze", run, ok=False)
        self.assertFalse((run / "frozen").exists())
        self.complete_reviewers(roles=roles)
        self.call("freeze", run)
        self.call("audit-packet", run)
        (run / "audit/audit.md").write_text("# Synthetic audit\n\n" + FIXTURE)
        self.call("synthesis-packet", run)
        (run / "synthesis/synthesis.md").write_text("# Synthetic synthesis\n\n" + FIXTURE)
        self.call("assemble", run)
        report = (run / "output/parecer.md").read_text()
        for role in roles:
            self.assertIn(f"# Synthetic R{role}", report)

    def test_emphases_must_match_reviewer_count(self):
        config = self.make_config(4, emphases={"1": "a", "2": "b", "3": "c"})
        self.call("prepare", self.pdf, self.root / "bad", "--config", config, ok=False)
        self.assertFalse((self.root / "bad").exists())

    def make_skill(self, name="checklist-sintetico"):
        folder = self.root / name
        folder.mkdir()
        (folder / "SKILL.md").write_text(
            "---\nname: checklist-sintetico\n---\n1. Item sintético A.\n2. Item sintético B.\n",
            encoding="utf-8")
        (folder / "exemplos.md").write_text("Exemplo sintético.", encoding="utf-8")
        return folder

    def test_reviewer_with_extra_skill(self):
        skill = self.make_skill()
        config = self.make_config(4)
        data = json.loads(config.read_text(encoding="utf-8"))
        data["reviewer_skills"] = {"4": [str(skill)]}
        config.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        run = self.root / "run_skill"
        self.call("prepare", self.pdf, run, "--config", config)
        packet = run / "packets/reviewer_4"
        self.assertTrue((packet / "skills/checklist-sintetico/SKILL.md").is_file())
        self.assertTrue((packet / "skills/checklist-sintetico/exemplos.md").is_file())
        start = (packet / "START_HERE.md").read_text(encoding="utf-8")
        self.assertIn("skills/checklist-sintetico/SKILL.md", start)
        self.assertIn('"extra_skills": ["checklist-sintetico"]', start)
        self.assertNotIn("{{", start)
        self.assertFalse((run / "packets/reviewer_1/skills").exists())
        record = json.loads((run / "run.json").read_text(encoding="utf-8"))
        self.assertEqual(record["reviewer_skills"]["4"][0]["name"], "checklist-sintetico")
        self.run = run
        self.complete_reviewers(roles=(1, 2, 3, 4))
        result = self.call("freeze", run, ok=False)
        self.assertIn("extra skills", result.stderr)
        self.assertFalse((run / "frozen").exists())
        path = packet / "execution.json"
        execution = json.loads(path.read_text())
        execution["extra_skills"] = ["checklist-sintetico"]
        path.write_text(json.dumps(execution))
        self.call("freeze", run)

    def test_extra_skill_without_skill_md_rejected(self):
        folder = self.root / "sem-skill"
        folder.mkdir()
        config = self.make_config(3)
        data = json.loads(config.read_text(encoding="utf-8"))
        data["reviewer_skills"] = {"2": [str(folder)]}
        config.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        result = self.call("prepare", self.pdf, self.root / "bad_skill", "--config", config, ok=False)
        self.assertIn("SKILL.md", result.stderr)
        self.assertFalse((self.root / "bad_skill").exists())

    def test_fewer_than_three_reviewers_rejected(self):
        self.call("prepare", self.pdf, self.root / "two", "--config", self.make_config(2), ok=False)
        self.assertFalse((self.root / "two").exists())

    def test_failed_isolation_declaration_blocks_freeze(self):
        self.complete_reviewers()
        path = self.run / "packets/reviewer_2/execution.json"
        data = json.loads(path.read_text())
        data["other_reviews_seen"] = True
        path.write_text(json.dumps(data))
        result = self.call("freeze", self.run, ok=False)
        self.assertIn("isolation", result.stderr)


if __name__ == "__main__":
    unittest.main()
