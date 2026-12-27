"""Locations, checksums and error reporting shared by the build and publishing steps."""

import hashlib
import os
import sys
from collections.abc import Callable, Iterable
from io import TextIOWrapper
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "_build"
REVISION = BUILD / "revision"

MANIFEST_NAME = "curriculum_manifest.yaml"
PUBLICATION_NAME = "publication.json"

# File types the platform serves besides lessons.
CONTENT_TYPES = {
    ".avif": "image/avif",
    ".csv": "text/csv; charset=utf-8",
    ".gif": "image/gif",
    ".jpeg": "image/jpeg",
    ".jpg": "image/jpeg",
    ".png": "image/png",
    ".svg": "image/svg+xml",
    ".webp": "image/webp",
}


class CurriculumError(Exception):
    """Something the author or publisher has to fix, with one line for each problem."""

    def __init__(self, problems: str | Iterable[str]) -> None:
        self.problems = [problems] if isinstance(problems, str) else list(problems)
        super().__init__("\n".join(self.problems))


def sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def run(command: Callable[[], None]) -> None:
    """Run a command, reporting problems without a traceback."""
    # On GitHub, this prefix also shows the problem in the summary of the workflow run.
    prefix = "::error::" if os.environ.get("GITHUB_ACTIONS") == "true" else "Error: "
    if isinstance(sys.stdout, TextIOWrapper):
        # Keeps messages in order with those of other programs in a log.
        sys.stdout.reconfigure(line_buffering=True)
    try:
        command()
    except CurriculumError as error:
        for problem in error.problems:
            print(prefix + problem.replace("\n", " "), file=sys.stderr)
        sys.exit(1)
