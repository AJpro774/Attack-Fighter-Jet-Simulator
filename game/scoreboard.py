"""Load and save a single best score on this computer."""

from __future__ import annotations

from pathlib import Path


def load_high_score(path: Path) -> int:
    """Return the saved score, or 0 if there isn't one yet."""
    try:
        text = path.read_text(encoding="utf-8").strip()
        return max(0, int(text))
    except (OSError, ValueError):
        return 0


def save_high_score(path: Path, score: int) -> None:
    """Write the best score. If the file can't be saved, keep playing anyway."""
    try:
        path.write_text(str(int(score)), encoding="utf-8")
    except OSError:
        pass
