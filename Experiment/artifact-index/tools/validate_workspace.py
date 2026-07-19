from __future__ import annotations

import csv
import json
import re
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[3]
LINK = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
SCAN_ROOTS = [ROOT / name for name in ("Context", "Experiment", "Paper", "Task", "Env", "Inbox")]


def validate_json(path: Path) -> None:
    if path.suffix == ".jsonl":
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if line.strip():
                try:
                    json.loads(line)
                except json.JSONDecodeError as error:
                    raise ValueError(f"{path}:{number}: {error}") from error
    else:
        json.loads(path.read_text())


def validate_csv(path: Path) -> None:
    with path.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        raise ValueError(f"empty CSV: {path}")
    width = len(rows[0])
    for number, row in enumerate(rows[1:], 2):
        if len(row) != width:
            raise ValueError(f"{path}:{number}: expected {width} columns, got {len(row)}")


def local_target(markdown: Path, raw: str) -> Path | None:
    target = raw.strip().strip("<>")
    if target.startswith(("http://", "https://", "mailto:", "#")):
        return None
    target = target.split("#", 1)[0]
    if not target:
        return None
    return (markdown.parent / unquote(target)).resolve()


def main() -> None:
    json_count = csv_count = markdown_count = link_count = 0
    missing: list[str] = []
    for root in SCAN_ROOTS:
        for path in root.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix in {".json", ".jsonl"}:
                validate_json(path)
                json_count += 1
            elif path.suffix == ".csv":
                validate_csv(path)
                csv_count += 1
            elif path.suffix == ".md":
                markdown_count += 1
                for raw in LINK.findall(path.read_text()):
                    target = local_target(path, raw)
                    if target is None:
                        continue
                    link_count += 1
                    if not target.exists():
                        missing.append(f"{path.relative_to(ROOT)} -> {raw}")
    result = {
        "json_jsonl": json_count,
        "csv": csv_count,
        "markdown": markdown_count,
        "local_links": link_count,
        "missing_links": len(missing),
    }
    print(json.dumps(result, ensure_ascii=False))
    if missing:
        print("\n".join(missing))
        raise SystemExit(1)


if __name__ == "__main__":
    main()
