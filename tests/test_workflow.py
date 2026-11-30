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
