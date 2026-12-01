"""Additional manager-owned acceptance for the two-turn live session trial."""

import subprocess
import sys
from pathlib import Path


def test_unicode_casefold(tmp_path: Path) -> None:
    (tmp_path / "german.md").write_text("Straße\n", encoding="utf-8")
    result = subprocess.run(
        [sys.executable, "notes.py", str(tmp_path), "STRASSE"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.splitlines() == ["german.md"]
