from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
MANIFEST = ROOT / "Archive/project-history/manifests/summer-school-research-before.sha256"
OUTPUT = ROOT / "Archive/project-history/manifests/migration-audit.json"


INDEX_CONTEXT = {
    "READING_BATCHES.md",
    "SOURCE_MANIFEST.md",
    "papers_master.csv",
    "reading_queue.jsonl",
    "second_tier_triage.md",
}
INDEX_AUDIT = {"read_paper_execution_log.csv", "extract_handoff.awk"}
REPORTS = {
    "RESEARCH_PROGRAM_DRAFT.md": "Context/research/roadmap/RESEARCH_PROGRAM.md",
    "ICLR_ROADMAP.md": "Context/research/roadmap/ICLR_ROADMAP.md",
    "DEEP_RESEARCH_VALIDATION.md": "Experiment/literature-audit/reports/DEEP_RESEARCH_VALIDATION.md",
    "SUMMER_SCHOOL_REPORT.md": "Archive/research-legacy/previous-deliverables/SUMMER_SCHOOL_REPORT_20260716.md",
    "SUMMER_SCHOOL_DECK_OUTLINE.md": "Archive/research-legacy/previous-deliverables/SUMMER_SCHOOL_DECK_OUTLINE_20260716.md",
    "DECISION_LOG.md": "Archive/research-legacy/DECISION_LOG_20260716.md",
}
PROPOSALS = {
    "STOP_CONDITION_AUDIT.md": "Context/research/project-selection/STOP_CONDITION_AUDIT.md",
    "closest_work_matrix.csv": "Context/research/project-selection/closest_work_matrix.csv",
    "novelty_collision.md": "Context/research/project-selection/novelty_collision.md",
    "paper_packaging.md": "Paper/submission-notes/PAPER_PACKAGING.md",
    "candidate_projects.md": "Archive/research-legacy/project-selection/candidate_projects.md",
    "project_scores.csv": "Archive/research-legacy/project-selection/project_scores.csv",
}


def destination(old: str) -> str | None:
    prefix = "summer-school-research/"
    relative = old.removeprefix(prefix)
    if relative == ".DS_Store":
        return None
    direct = {
        "papers/": "Context/research/literature/paper-capsules/",
        "readpaper_skill/": "Experiment/literature-audit/readpaper-workspace/",
        "syntheses/": "Context/research/syntheses/",
        "pilots/": "Experiment/pilots/",
    }
    for source, target in direct.items():
        if relative.startswith(source):
            return target + relative.removeprefix(source)
    if relative.startswith("00_index/"):
        name = relative.removeprefix("00_index/")
        if name in INDEX_CONTEXT:
            return f"Context/research/literature/index/{name}"
        if name == "read_paper_execution_log.csv":
            return "Experiment/literature-audit/read_paper_execution_log.csv"
        if name == "extract_handoff.awk":
            return "Experiment/literature-audit/tools/extract_handoff.awk"
        return f"Experiment/artifact-index/{name}"
    if relative.startswith("reports/"):
        return REPORTS[relative.removeprefix("reports/")]
    if relative.startswith("proposals/"):
        return PROPOSALS[relative.removeprefix("proposals/")]
    raise ValueError(f"unmapped path: {old}")


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    rows = []
    for line in MANIFEST.read_text().splitlines():
        old_hash, old_path = line.split(maxsplit=1)
        new_relative = destination(old_path)
        if new_relative is None:
            rows.append({"old": old_path, "new": None, "status": "removed_cache"})
            continue
        new_path = ROOT / new_relative
        if not new_path.exists():
            rows.append({"old": old_path, "new": new_relative, "status": "missing"})
            continue
        new_hash = sha256(new_path)
        rows.append(
            {
                "old": old_path,
                "new": new_relative,
                "status": "preserved" if new_hash == old_hash else "modified_after_migration",
                "old_sha256": old_hash,
                "new_sha256": new_hash,
            }
        )
    counts: dict[str, int] = {}
    for row in rows:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    report = {"source_files": len(rows), "counts": counts, "entries": rows}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"source_files": len(rows), "counts": counts}, ensure_ascii=False))
    if counts.get("missing", 0):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
