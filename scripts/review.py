#!/usr/bin/env python3
"""Prepare, freeze and assemble manuscript reviews. No network or model calls."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
MIN_REVIEWERS = 3


def roles_from(config: dict) -> tuple[int, ...]:
    """Reviewer ids 1..N from the config; N >= 3 and one emphasis per reviewer."""
    count = config.get("reviewer_count")
    if not isinstance(count, int) or isinstance(count, bool) or count < MIN_REVIEWERS:
        raise ValueError(f"reviewer_count must be an integer >= {MIN_REVIEWERS}")
    roles = tuple(range(1, count + 1))
    emphases = config.get("reviewer_emphases") or {}
    expected = {str(role) for role in roles}
    if set(emphases) != expected:
        raise ValueError(f"reviewer_emphases must have exactly the keys {sorted(expected, key=int)}")
    for key, text in emphases.items():
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"reviewer_emphases[{key}] is empty")
    return roles


def run_roles(run: Path) -> tuple[int, ...]:
    return roles_from(read_json(run / "config.json"))


def skills_from(config: dict, roles: tuple[int, ...]) -> dict[int, list[Path]]:
    """Extra review skills per reviewer: {"4": ["skills/my-skill", "C:/abs/path/other"]}.

    Relative paths are resolved from the kit root. Each folder must contain SKILL.md.
    These skills are not pinned in sources.lock.json; their copies are hashed in run.json.
    """
    mapping = config.get("reviewer_skills") or {}
    if not isinstance(mapping, dict):
        raise ValueError("reviewer_skills must map reviewer ids to lists of skill folders")
    valid = {str(role) for role in roles}
    result = {}
    for key, items in mapping.items():
        if key not in valid:
            raise ValueError(f"reviewer_skills[{key}]: there is no reviewer with this id")
        if isinstance(items, str):
            items = [items]
        if not isinstance(items, list) or not items:
            raise ValueError(f"reviewer_skills[{key}] must be a non-empty list of skill folders")
        folders, names = [], set()
        for item in items:
            folder = Path(item).expanduser()
            if not folder.is_absolute():
                folder = ROOT / folder
            folder = folder.resolve()
            if not (folder / "SKILL.md").is_file():
                raise ValueError(f"reviewer_skills[{key}]: SKILL.md not found in {folder}")
            if folder.name in names:
                raise ValueError(f"reviewer_skills[{key}]: two skills named {folder.name}")
            names.add(folder.name)
            folders.append(folder)
        result[int(key)] = folders
    return result


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def now():
    return datetime.now(timezone.utc).isoformat()


def contained(root: Path, relative: str) -> Path:
    candidate = (root / relative).resolve()
    if not candidate.is_relative_to(root.resolve()):
        raise ValueError(f"Path outside root: {relative}")
    return candidate


def check_hashes(root: Path, hashes: dict):
    for relative, expected in hashes.items():
        path = contained(root, relative)
        if not path.is_file() or sha(path) != expected:
            raise ValueError(f"Missing or changed file: {path}")


def verify_sources(root=ROOT):
    lock = read_json(root / "sources.lock.json")
    hashes = {}
    for source in lock["sources"]:
        for item in source["files"]:
            hashes[f'{source["prefix"]}/{item["path"]}'] = item["sha256"]
    check_hashes(root, hashes)
    actual = {str(p.relative_to(root)).replace("\\", "/")
              for p in (root / "vendor").rglob("*") if p.is_file()}
    if actual != set(hashes):
        raise ValueError("Untracked files in vendor; use the pinned snapshot without additions")
    return len(hashes)


def tree_hashes(root: Path):
    return {p.relative_to(root).as_posix(): sha(p)
            for p in sorted(root.rglob("*")) if p.is_file()}


def tool_commit():
    try:
        result = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"],
                                capture_output=True, text=True, check=False)
    except OSError:
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def require_text(path: Path):
    if not path.is_file():
        raise ValueError(f"Required output not found: {path}")
    text = path.read_text(encoding="utf-8").strip()
    if len(text) < 200 or "[PREENCHER]" in text:
        raise ValueError(f"Output is empty or still a template: {path}")
    return text


def verify_run(run: Path, frozen=False):
    record = read_json(run / "run.json")
    check_hashes(run, record["prepared_file_sha256"])
    if frozen:
        lock = read_json(run / "frozen/manifest.json")
        check_hashes(run / "frozen", lock["frozen_file_sha256"])
        check_hashes(run, lock["original_review_sha256"])
    return record


def write_exclusive(path: Path, text: str):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(text)


def prepare(args):
    import pymupdf
    verify_sources()
    manuscript = args.manuscript.resolve()
    config = read_json(args.config)
    roles = roles_from(config)
    extra_skills = skills_from(config, roles)
    if config.get("review_context") != "author_presubmission":
        raise ValueError("This orchestration is scoped to author-authorized presubmission review")
    if config.get("authorization_basis") != "explicit_author_request":
        raise ValueError("Record the author's authorization before processing the manuscript")
    if not manuscript.is_file():
        raise ValueError(f"Manuscript not found: {manuscript}")
    run = args.run.resolve()
    if run.exists():
        raise ValueError(f"Run already exists; choose a new run name: {run}")
    run.mkdir(parents=True)
    try:
        source = run / "source"
        pages = source / "pages"
        pages.mkdir(parents=True)
        shutil.copyfile(manuscript, source / "manuscript.pdf")
        text_pages = []
        with pymupdf.open(source / "manuscript.pdf") as doc:
            if doc.needs_pass:
                raise ValueError("Password-protected PDF; provide an accessible copy")
            if len(doc) == 0:
                raise ValueError("PDF contains no pages")
            for number, page in enumerate(doc, 1):
                text = page.get_text(sort=False)
                (pages / f"page_{number:02d}.txt").write_text(text, encoding="utf-8")
                page.get_pixmap(dpi=100, alpha=False, annots=False).save(
                    str(pages / f"page_{number:02d}.png"))
                text_pages.append(f"\n===== PDF PAGE {number} =====\n{text}")
            page_count = len(doc)
        (source / "manuscript.txt").write_text("".join(text_pages), encoding="utf-8")
        write_json(run / "config.json", config)
        shutil.copyfile(ROOT / "sources.lock.json", run / "sources.lock.json")
        prompts = run / "protocol"
        shutil.copytree(ROOT / "prompts", prompts)
        shutil.copyfile(ROOT / "templates/review.md", prompts / "review_template.md")
        shutil.copyfile(ROOT / "docs/ADAPTATIONS.md", prompts / "ADAPTATIONS.md")
        shutil.copyfile(ROOT / "THIRD_PARTY_NOTICES.md", prompts / "THIRD_PARTY_NOTICES.md")
        for role in roles:
            packet = run / "packets" / f"reviewer_{role}"
            packet.mkdir(parents=True)
            shutil.copytree(source, packet / "source")
            shutil.copytree(ROOT / "vendor", packet / "vendor")
            shutil.copyfile(run / "config.json", packet / "config.json")
            shutil.copyfile(prompts / "review_template.md", packet / "review_template.md")
            shutil.copyfile(prompts / "ADAPTATIONS.md", packet / "ADAPTATIONS.md")
            common = (prompts / "reviewer.md").read_text(encoding="utf-8")
            common = common.replace("{{REVIEWER_ID}}", str(role)).replace(
                "{{EMPHASIS}}", config["reviewer_emphases"][str(role)])
            folders = extra_skills.get(role, [])
            if folders:
                for folder in folders:
                    shutil.copytree(folder, packet / "skills" / folder.name,
                                    ignore=shutil.ignore_patterns(".git", "__pycache__", "*.pyc"))
                block = (prompts / "reviewer_skills.md").read_text(encoding="utf-8")
                block = block.replace("{{REVIEWER_ID}}", str(role)).replace(
                    "{{SKILL_LIST}}", "\n".join(f"- `skills/{f.name}/SKILL.md`" for f in folders)).replace(
                    "{{SKILL_NAMES}}", json.dumps([f.name for f in folders], ensure_ascii=False))
                common = common.rstrip() + "\n\n" + block
            (packet / "START_HERE.md").write_text(common, encoding="utf-8")
        record = {
            "schema_version": 1, "created_at": now(), "original_filename": manuscript.name,
            "manuscript_sha256": sha(source / "manuscript.pdf"), "page_count": page_count,
            "text_characters": sum(len(t) for t in text_pages),
            "text_extraction": "PyMuPDF get_text(sort=False); no OCR; PDF and images are authoritative",
            "rendering": "100 dpi; PDF annotations hidden; baked-in highlights remain visible",
            "kit_git_commit": tool_commit(), "python": platform.python_version(),
            "pymupdf": importlib.metadata.version("PyMuPDF"),
            "network_calls_by_this_script": False,
            "model_processing": "Not launched by this script. Record actual model/service in execution.json",
            "isolation": "Separate packets and required fresh contexts; not an OS security sandbox",
            "reviewer_skills": {
                str(role): [{"name": f.name, "source": str(f), "skill_md_sha256": sha(f / "SKILL.md")}
                            for f in folders]
                for role, folders in extra_skills.items()},
            "prepared_file_sha256": tree_hashes(run)
        }
        write_json(run / "run.json", record)
    except Exception:
        shutil.rmtree(run)
        raise
    print(f"Prepared {page_count} pages and {len(roles)} reviewer packets in {run}")
    if record["text_characters"] < page_count * 80:
        print("Low text extraction: inspect page images; OCR may be needed. No OCR was performed.")


def freeze(args):
    run = args.run.resolve()
    record = verify_run(run)
    required_skills = record.get("reviewer_skills", {})
    destination = run / "frozen"
    if destination.exists():
        raise ValueError("Reviews already frozen; create a new run to revise the protocol or manuscript")
    roles = run_roles(run)
    files = []
    executions = {}
    for role in roles:
        packet = run / "packets" / f"reviewer_{role}"
        review = packet / "review.md"
        require_text(review)
        execution = read_json(packet / "execution.json")
        if execution.get("reviewer_id") != role or execution.get("fresh_context") is not True:
            raise ValueError(f"Reviewer {role}: record a fresh context and the matching reviewer_id")
        if execution.get("other_reviews_seen") is not False:
            raise ValueError(f"Reviewer {role}: isolation not attested; do not claim independent reviews")
        required = {s["name"] for s in required_skills.get(str(role), [])}
        missing = required - set(execution.get("extra_skills") or [])
        if missing:
            raise ValueError(f"Reviewer {role}: extra skills not declared as applied in execution.json: "
                             f"{sorted(missing)}")
        executions[str(role)] = execution
        files.extend([review, packet / "execution.json"])
    destination.mkdir()
    originals = {}
    for file in files:
        role = file.parent.name
        target = destination / (f"{role}.md" if file.name == "review.md" else f"{role}.execution.json")
        shutil.copyfile(file, target)
        originals[file.relative_to(run).as_posix()] = sha(file)
    write_json(destination / "manifest.json", {
        "frozen_at": now(), "isolation_note": "Reviewer declarations, not an independent attestation",
        "original_review_sha256": originals, "frozen_file_sha256": tree_hashes(destination),
        "executions": executions})
    print(f"Frozen {len(roles)} reviews with SHA-256 hashes: {destination}")


def stage_packet(args, kind):
    run = args.run.resolve()
    verify_run(run, frozen=True)
    destination = run / kind
    if destination.exists():
        raise ValueError(f"Packet already exists: {destination}")
    if kind == "synthesis":
        require_text(run / "audit/audit.md")
    destination.mkdir()
    shutil.copytree(run / "source", destination / "source")
    shutil.copytree(run / "frozen", destination / "frozen")
    shutil.copyfile(run / "config.json", destination / "config.json")
    shutil.copyfile(run / "protocol/ADAPTATIONS.md", destination / "ADAPTATIONS.md")
    shutil.copyfile(run / "protocol/THIRD_PARTY_NOTICES.md", destination / "THIRD_PARTY_NOTICES.md")
    shutil.copyfile(run / "sources.lock.json", destination / "sources.lock.json")
    shutil.copyfile(run / f"protocol/{kind}.md", destination / "START_HERE.md")
    if kind == "synthesis":
        shutil.copyfile(run / "audit/audit.md", destination / "audit.md")
    write_json(destination / "packet.lock.json", tree_hashes(destination))
    print(f"Prepared {kind} packet: {destination}")


def assemble(args):
    run = args.run.resolve()
    record = verify_run(run, frozen=True)
    for name in ("audit", "synthesis"):
        check_hashes(run / name, read_json(run / name / "packet.lock.json"))
    synthesis = require_text(run / "synthesis/synthesis.md")
    audit = require_text(run / "audit/audit.md")
    if sha(run / "audit/audit.md") != sha(run / "synthesis/audit.md"):
        raise ValueError("Audit changed after synthesis packet creation; do not silently mix revisions")
    output = run / "output"
    output.mkdir(exist_ok=True)
    parts = [synthesis, "# Auditoria posterior aos pareceres\n\n" + audit,
             "# Apêndices\n\nLeituras assistidas por IA, preservadas após congelamento."]
    for role in run_roles(run):
        parts.append(require_text(run / f"frozen/reviewer_{role}.md"))
    write_exclusive(output / "parecer.md", "\n\n---\n\n".join(parts) + "\n")
    write_json(output / "provenance.json", {
        "assembled_at": now(), "manuscript_sha256": record["manuscript_sha256"],
        "run_manifest_sha256": sha(run / "run.json"),
        "frozen_manifest_sha256": sha(run / "frozen/manifest.json"),
        "audit_sha256": sha(run / "audit/audit.md"),
        "synthesis_sha256": sha(run / "synthesis/synthesis.md"),
        "report_sha256": sha(output / "parecer.md")})
    print(f"Assembled report: {output / 'parecer.md'}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("verify-sources", help="Check every pinned upstream file")
    prep = sub.add_parser("prepare", help="Create immutable inputs and one packet per reviewer (reviewer_count in the config)")
    prep.add_argument("manuscript", type=Path)
    prep.add_argument("run", type=Path)
    prep.add_argument("--config", type=Path, default=ROOT / "config/ieee-general.json")
    for command in ("freeze", "audit-packet", "synthesis-packet", "assemble", "check"):
        sub.add_parser(command).add_argument("run", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "verify-sources":
            print(f"Verified {verify_sources()} upstream files")
        elif args.command == "prepare": prepare(args)
        elif args.command == "freeze": freeze(args)
        elif args.command == "audit-packet": stage_packet(args, "audit")
        elif args.command == "synthesis-packet": stage_packet(args, "synthesis")
        elif args.command == "assemble": assemble(args)
        else:
            verify_run(args.run.resolve(), frozen=(args.run / "frozen").exists())
            print("Prepared inputs and existing frozen reports match their hashes")
    except (ValueError, OSError, json.JSONDecodeError, KeyError) as exc:
        parser.exit(1, f"Error: {exc}\n")


if __name__ == "__main__":
    main()
