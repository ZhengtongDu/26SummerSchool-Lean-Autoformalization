from __future__ import annotations

import subprocess
import tempfile
import time
from pathlib import Path

from .diagnostics import parse_lean_diagnostics
from .models import LeanObservation


class LeanRunner:
    def __init__(self, lean_binary: str = "lean", timeout_seconds: int = 10):
        self.lean_binary = lean_binary
        self.timeout_seconds = timeout_seconds

    def version(self) -> str:
        result = subprocess.run(
            [self.lean_binary, "--version"], capture_output=True, text=True, check=False
        )
        return (result.stdout or result.stderr).strip()

    def compile(self, source: str) -> LeanObservation:
        started = time.perf_counter()
        try:
            with tempfile.TemporaryDirectory(prefix="lean-agent-") as tmp:
                source_path = Path(tmp) / "Candidate.lean"
                source_path.write_text(source.rstrip() + "\n", encoding="utf-8")
                result = subprocess.run(
                    [self.lean_binary, source_path.name],
                    cwd=tmp,
                    capture_output=True,
                    text=True,
                    timeout=self.timeout_seconds,
                    check=False,
                )
            elapsed_ms = (time.perf_counter() - started) * 1000
            combined = "\n".join(part for part in [result.stdout, result.stderr] if part)
            diagnostics = parse_lean_diagnostics(combined, result.returncode)
            primary = next(
                (item.category for item in diagnostics if item.severity == "error"),
                "success" if result.returncode == 0 else "other_lean_error",
            )
            return LeanObservation(
                success=result.returncode == 0,
                exit_code=result.returncode,
                stdout=result.stdout,
                stderr=result.stderr,
                diagnostics=diagnostics,
                primary_category=primary,
                elapsed_ms=round(elapsed_ms, 3),
            )
        except subprocess.TimeoutExpired as error:
            elapsed_ms = (time.perf_counter() - started) * 1000
            stdout = error.stdout or ""
            stderr = error.stderr or ""
            if isinstance(stdout, bytes):
                stdout = stdout.decode("utf-8", errors="replace")
            if isinstance(stderr, bytes):
                stderr = stderr.decode("utf-8", errors="replace")
            return LeanObservation(
                success=False,
                exit_code=124,
                stdout=stdout,
                stderr=stderr,
                diagnostics=[],
                primary_category="timeout",
                elapsed_ms=round(elapsed_ms, 3),
                timed_out=True,
            )
