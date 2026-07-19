#!/usr/bin/env python3
"""Serve the tutorial and append completed study sessions to a local JSONL log."""

from __future__ import annotations

import argparse
import ipaddress
import json
import shutil
import subprocess
import tempfile
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parent
LOG_PATH = ROOT / "data" / "study-log.jsonl"
CHAPTER_NOTES_PATH = ROOT / "data" / "chapter0-notes.json"
CHAPTER_NOTES_MD_PATH = ROOT / "notes" / "chapter0-functional-programming.md"
LEAN_PLAYGROUND_ROOT = ROOT / "lean-playground"
LOG_LOCK = threading.Lock()
LEAN_COMPILE_LOCK = threading.BoundedSemaphore(2)
MAX_BODY_BYTES = 64 * 1024
MAX_NOTES_BODY_BYTES = 256 * 1024
MAX_LEAN_BODY_BYTES = 256 * 1024
NOTE_SECTIONS = (
    ("guide", "00 · 阅读方法"),
    ("guessing-game", "01 · 猜数游戏：把失败和副作用写进类型"),
    ("monad-ops", "02 · Monad：pure、map、join 与 bind"),
    ("do-notation", "03 · do-notation：扁平语法，仍然是 bind"),
    ("lists-fold", "04 · 列表与左折叠：两种递归形状"),
    ("comprehension", "05 · Monad 推导式：从数学记号到宏展开"),
    ("lawful-monad", "06 · LawfulMonad：编程接口与数学定律分层"),
    ("props-types", "07 · Propositions as Types：程序与证明是同一项活动"),
    ("list-theorems", "08 · 列表定理与 Vec：从事后证明到类型携带不变量"),
    ("more-monads", "09 · State 与 Identity：语法树、解释器和效果边界"),
    ("next-reading", "10 · 继续阅读"),
)


class TutorialHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _send_json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        route = self.path.split("?", 1)[0]
        if route == "/api/chapter-notes":
            payload: dict[str, Any] = {"version": 1, "updatedAt": None, "sections": {}}
            if CHAPTER_NOTES_PATH.exists():
                try:
                    value = json.loads(CHAPTER_NOTES_PATH.read_text(encoding="utf-8"))
                    if isinstance(value, dict):
                        payload = value
                except (OSError, json.JSONDecodeError):
                    pass
            self._send_json(payload)
            return
        if route == "/api/lean/status":
            lean = shutil.which("lean")
            lake = shutil.which("lake")
            if not lean or not lake:
                self._send_json({"available": False, "error": "Lean or Lake is not on PATH"})
                return
            try:
                version = subprocess.run(
                    [lean, "--version"],
                    cwd=LEAN_PLAYGROUND_ROOT,
                    capture_output=True,
                    text=True,
                    timeout=5,
                    check=False,
                ).stdout.strip()
            except (OSError, subprocess.TimeoutExpired):
                version = "Lean is installed but its version could not be read"
            self._send_json({"available": True, "version": version})
            return
        if route != "/api/study-log":
            return super().do_GET()

        sessions: list[dict[str, Any]] = []
        if LOG_PATH.exists():
            with LOG_LOCK, LOG_PATH.open(encoding="utf-8") as handle:
                for line in handle:
                    try:
                        value = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if isinstance(value, dict):
                        sessions.append(value)
        self._send_json(sessions[-1000:])

    def do_POST(self) -> None:
        route = self.path.split("?", 1)[0]
        if route == "/api/lean/run":
            self._run_lean()
            return
        if route != "/api/study-log":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json({"error": "invalid content length"}, HTTPStatus.BAD_REQUEST)
            return
        if length <= 0 or length > MAX_BODY_BYTES:
            self._send_json({"error": "invalid request size"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            session = json.loads(self.rfile.read(length))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json({"error": "invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return
        required = {"id", "startedAt", "endedAt", "durationSeconds", "course", "moduleTitle"}
        if not isinstance(session, dict) or not required.issubset(session):
            self._send_json({"error": "missing session fields"}, HTTPStatus.BAD_REQUEST)
            return

        LOG_PATH.parent.mkdir(parents=True, exist_ok=True)
        line = json.dumps(session, ensure_ascii=False, separators=(",", ":"))
        with LOG_LOCK, LOG_PATH.open("a", encoding="utf-8") as handle:
            handle.write(line + "\n")
        self._send_json({"ok": True, "path": "data/study-log.jsonl"}, HTTPStatus.CREATED)

    def _run_lean(self) -> None:
        try:
            client_ip = ipaddress.ip_address(self.client_address[0].split("%", 1)[0])
        except ValueError:
            self._send_json({"error": "invalid client address"}, HTTPStatus.FORBIDDEN)
            return
        if not client_ip.is_loopback:
            self._send_json({"error": "Lean execution is available only from this computer"}, HTTPStatus.FORBIDDEN)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json({"error": "invalid content length"}, HTTPStatus.BAD_REQUEST)
            return
        if length <= 0 or length > MAX_LEAN_BODY_BYTES:
            self._send_json({"error": "invalid request size"}, HTTPStatus.BAD_REQUEST)
            return
        if self.headers.get_content_type() != "application/json":
            self._send_json({"error": "content type must be application/json"}, HTTPStatus.UNSUPPORTED_MEDIA_TYPE)
            return

        try:
            payload = json.loads(self.rfile.read(length))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json({"error": "invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return
        if not isinstance(payload, dict):
            self._send_json({"error": "invalid compile payload"}, HTTPStatus.BAD_REQUEST)
            return
        code = payload.get("code")
        stdin = payload.get("stdin", "")
        mode = payload.get("mode", "check")
        if not isinstance(code, str) or not code.strip() or len(code) > 120_000:
            self._send_json({"error": "invalid Lean source"}, HTTPStatus.BAD_REQUEST)
            return
        if not isinstance(stdin, str) or len(stdin) > 20_000:
            self._send_json({"error": "invalid stdin"}, HTTPStatus.BAD_REQUEST)
            return
        if mode not in {"check", "run"}:
            self._send_json({"error": "mode must be check or run"}, HTTPStatus.BAD_REQUEST)
            return

        lake = shutil.which("lake")
        if not lake or not LEAN_PLAYGROUND_ROOT.exists():
            self._send_json({"error": "local Lean playground is not available"}, HTTPStatus.SERVICE_UNAVAILABLE)
            return

        started = time.monotonic()
        try:
            with LEAN_COMPILE_LOCK, tempfile.TemporaryDirectory(prefix="ai4math-lean-") as temp_dir:
                source_path = Path(temp_dir) / "Main.lean"
                source_path.write_text(code, encoding="utf-8")
                command = [lake, "env", "lean"]
                if mode == "run":
                    command.append("--run")
                command.append(str(source_path))
                completed = subprocess.run(
                    command,
                    cwd=LEAN_PLAYGROUND_ROOT,
                    input=stdin if mode == "run" else None,
                    capture_output=True,
                    text=True,
                    timeout=12,
                    check=False,
                )
                stdout = completed.stdout.replace(str(source_path), "Main.lean")
                stderr = completed.stderr.replace(str(source_path), "Main.lean")
                self._send_json({
                    "ok": completed.returncode == 0,
                    "exitCode": completed.returncode,
                    "stdout": stdout,
                    "stderr": stderr,
                    "durationMs": round((time.monotonic() - started) * 1000),
                    "mode": mode,
                })
        except subprocess.TimeoutExpired as error:
            stdout = (error.stdout or "") if isinstance(error.stdout, str) else ""
            stderr = (error.stderr or "") if isinstance(error.stderr, str) else ""
            self._send_json({
                "ok": False,
                "exitCode": None,
                "stdout": stdout,
                "stderr": stderr,
                "durationMs": round((time.monotonic() - started) * 1000),
                "mode": mode,
                "timedOut": True,
            })
        except OSError as error:
            self._send_json({"error": str(error)}, HTTPStatus.SERVICE_UNAVAILABLE)

    def do_PUT(self) -> None:
        if self.path.split("?", 1)[0] != "/api/chapter-notes":
            self.send_error(HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send_json({"error": "invalid content length"}, HTTPStatus.BAD_REQUEST)
            return
        if length <= 0 or length > MAX_NOTES_BODY_BYTES:
            self._send_json({"error": "invalid request size"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            payload = json.loads(self.rfile.read(length))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json({"error": "invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return
        notes = self._normalize_notes(payload)
        if notes is None:
            self._send_json({"error": "invalid notes payload"}, HTTPStatus.BAD_REQUEST)
            return

        CHAPTER_NOTES_PATH.parent.mkdir(parents=True, exist_ok=True)
        CHAPTER_NOTES_MD_PATH.parent.mkdir(parents=True, exist_ok=True)
        with LOG_LOCK:
            CHAPTER_NOTES_PATH.write_text(
                json.dumps(notes, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            CHAPTER_NOTES_MD_PATH.write_text(self._notes_markdown(notes), encoding="utf-8")
        self._send_json(
            {"ok": True, "paths": ["data/chapter0-notes.json", "notes/chapter0-functional-programming.md"]}
        )

    @staticmethod
    def _normalize_notes(payload: Any) -> dict[str, Any] | None:
        if not isinstance(payload, dict):
            return None
        updated_at = payload.get("updatedAt")
        sections = payload.get("sections")
        if updated_at is not None and not isinstance(updated_at, str):
            return None
        if not isinstance(sections, dict):
            return None

        normalized_sections: dict[str, dict[str, Any]] = {}
        for section_id, _ in NOTE_SECTIONS:
            value = sections.get(section_id)
            if value is None:
                continue
            if not isinstance(value, dict):
                return None
            text = value.get("text", "")
            if not isinstance(text, str) or len(text) > 50_000:
                return None
            normalized_sections[section_id] = {
                "text": text,
                "question": bool(value.get("question", False)),
            }
        return {"version": 1, "updatedAt": updated_at, "sections": normalized_sections}

    @staticmethod
    def _notes_markdown(notes: dict[str, Any]) -> str:
        sections = notes["sections"]
        questions = [title for section_id, title in NOTE_SECTIONS if sections.get(section_id, {}).get("question")]
        lines = [
            "# Chapter 0 · Functional Programming in Lean 学习笔记",
            "",
            "- 来源：https://initial-algebra.net/zju-26-07/0-functional-programming/",
            f"- 最近更新：{notes.get('updatedAt') or '尚未记录'}",
            "",
            "## 待答疑索引",
            "",
        ]
        lines.extend(f"- {title}" for title in questions)
        if not questions:
            lines.append("- 暂无")
        for section_id, title in NOTE_SECTIONS:
            value = sections.get(section_id, {})
            text = str(value.get("text", "")).strip() or "_暂无笔记_"
            lines.extend(["", f"## {title}", ""])
            if value.get("question"):
                lines.extend(["> [!question] 待答疑", ""])
            lines.append(text)
        return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--open", action="store_true", help="open the tutorial in the default browser")
    args = parser.parse_args()
    server = ThreadingHTTPServer((args.host, args.port), TutorialHandler)
    url = f"http://{args.host}:{args.port}/"
    print(f"Tutorial: {url}", flush=True)
    print(f"Study log: {LOG_PATH}", flush=True)
    if args.open:
        threading.Timer(0.5, webbrowser.open, args=(url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
