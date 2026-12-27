"""Validate the manifest, run and render every lesson, and assemble a revision.

uv run python -m tools.build            build everything into _build/revision
uv run python -m tools.build --check    only check the manifest and source files
"""

import argparse
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

from tools.common import (
    BUILD,
    MANIFEST_NAME,
    PUBLICATION_NAME,
    REVISION,
    ROOT,
    CurriculumError,
    run,
    sha256,
)

HTML = BUILD / "html"
# The page about the project, which is not a lesson and may be left out.
ABOUT = "about"
R_CELL = re.compile(r"^\s*`{3,}\{r\b", re.MULTILINE)
DATA_FILE = re.compile(r"""["'](resources/[\w./-]+)["']""")


def load_sources(root: Path) -> dict[str, str]:
    """Check the manifest and return the source file of each lesson, by key."""
    from tools.platform_schema import ManifestError, parse_manifest

    try:
        manifest = parse_manifest((root / MANIFEST_NAME).read_bytes())
    except ManifestError as error:
        raise CurriculumError(f"{MANIFEST_NAME}: {error}") from error

    sources = {lesson.key: lesson.source for lesson in manifest.lessons()}
    # Compared as text, so that differences in letter case are noticed on every system.
    found = {
        file.relative_to(root).as_posix()
        for file in (root / "paths").rglob("*.qmd")
        # Quarto also skips these, so they can hold drafts.
        if not any(part.startswith(("_", ".")) for part in file.relative_to(root).parts)
    }
    listed = set(sources.values())
    problems = [
        *(f"{MANIFEST_NAME}: {source} does not exist" for source in sorted(listed - found)),
        *(
            f"{source} is not in {MANIFEST_NAME}. Start its name with _ to keep it as a draft"
            for source in sorted(found - listed)
        ),
    ]
    problems += [
        f"{source}: lessons use Python, but this one contains R code"
        for source in sorted(listed & found)
        if R_CELL.search((root / source).read_text(encoding="utf-8"))
    ]
    if problems:
        raise CurriculumError(problems)
    return sources


def render() -> None:
    """Run the code in every lesson and render it. Any error in a lesson stops the build."""
    quarto = shutil.which("quarto")
    if quarto is None:
        raise CurriculumError("Quarto is not installed. See https://quarto.org/docs/get-started/")
    # A profile that makes Plotly write charts as data. Copied, because IPython writes to it.
    profile = BUILD / "ipython"
    shutil.copytree(ROOT / "tools" / "ipython", profile)
    environment = os.environ | {"IPYTHONDIR": str(profile), "QUARTO_PYTHON": sys.executable}
    # A kernel left running from an earlier build would not use this profile.
    command = [quarto, "render", "--no-execute-daemon"]
    if subprocess.run(command, cwd=ROOT, env=environment, check=False).returncode != 0:  # noqa: S603
        raise CurriculumError("Quarto could not render the lessons. The reason is shown above")


def assemble(root: Path, html: Path, output: Path, sources: dict[str, str]) -> int:
    """Check the rendered lessons and write the files of a revision. Returns how many."""
    from tools.lesson_html import check_lesson
    from tools.platform_schema import Publication, RenderedLesson

    pages = {key: source.removesuffix(".qmd") + ".html" for key, source in sources.items()}
    files: dict[str, bytes] = {MANIFEST_NAME: (root / MANIFEST_NAME).read_bytes()}
    lessons: dict[str, RenderedLesson] = {}
    problems: list[str] = []

    def add(source: str, page: str) -> RenderedLesson | None:
        rendered = html / page
        if not rendered.is_file():
            problems.append(f"{source}: was not rendered")
            return None
        lesson = check_lesson(rendered.read_text(encoding="utf-8"), page, pages.values())
        # Learners can run the code on the platform, so it needs the files that the code reads.
        code = (root / source).read_text(encoding="utf-8")
        data = {name for name in DATA_FILE.findall(code) if (root / name).is_file()}
        for asset in sorted(lesson.assets | data):
            # Charts are created while rendering. Other files come from the repository.
            file = next((base / asset for base in (html, root) if (base / asset).is_file()), None)
            if file is None:
                lesson.problems.append(f"refers to a file that does not exist: {asset}")
            else:
                files[asset] = file.read_bytes()
        problems.extend(f"{source}: {problem}" for problem in lesson.problems)
        files[page] = lesson.html.encode()
        return RenderedLesson(path=page, sha256=sha256(files[page]))

    for key, page in pages.items():
        if lesson := add(sources[key], page):
            lessons[key] = lesson
    about = add(f"{ABOUT}.qmd", f"{ABOUT}.html") if (root / f"{ABOUT}.qmd").is_file() else None
    if problems:
        raise CurriculumError(problems)

    publication = Publication(
        manifest_sha256=sha256(files[MANIFEST_NAME]), lessons=lessons, about=about
    )
    files[PUBLICATION_NAME] = publication.model_dump_json(indent=2).encode() + b"\n"
    for name, content in files.items():
        (output / name).parent.mkdir(parents=True, exist_ok=True)
        (output / name).write_bytes(content)
    return len(files)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build the curriculum.")
    parser.add_argument("--check", action="store_true", help="only check the manifest and sources")
    only_check = parser.parse_args().check

    sources = load_sources(ROOT)
    print(f"The manifest is valid and lists {len(sources)} lessons")
    if only_check:
        return
    # Nothing from an earlier build may end up in this revision.
    shutil.rmtree(BUILD, ignore_errors=True)
    BUILD.mkdir()
    render()
    count = assemble(ROOT, HTML, REVISION, sources)
    print(f"Built {count} files in {REVISION.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    run(main)
