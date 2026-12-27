import json
import runpy
import shutil
import subprocess
from pathlib import Path

import plotly.graph_objects as go
import plotly.io as pio
import pytest

from tools.build import assemble, load_sources
from tools.common import MANIFEST_NAME, ROOT, CurriculumError, sha256
from tools.platform_schema import Publication

MANIFEST = """
version: 1
paths:
  - key: stats
    slug: stats
    title: Statistics
    courses:
      - key: basics
        slug: basics
        title: Basics
        sections:
          - key: first
            title: First
            lessons:
              - {key: one, slug: one, title: One, source: paths/one.qmd}
              - {key: two, slug: two, title: Two, source: paths/two.qmd}
"""
SOURCES = {"one": "paths/one.qmd", "two": "paths/two.qmd"}


@pytest.fixture
def root(tmp_path: Path) -> Path:
    """Create a small curriculum with rendered lessons."""
    root = tmp_path / "curriculum"
    for folder in ("paths", "resources", "html/paths/one_files"):
        (root / folder).mkdir(parents=True)
    (root / MANIFEST_NAME).write_text(MANIFEST)
    (root / "resources" / "data.csv").write_text("a,b\n")
    (root / "html/paths/one_files/plot.png").write_bytes(b"png")
    for name in ("one", "two"):
        (root / "paths" / f"{name}.qmd").write_text(name)
        (root / "html/paths" / f"{name}.html").write_text(f"<body><p>{name}</p></body>")
    return root


def test_sources_come_from_the_manifest(root: Path) -> None:
    (root / "paths" / "_draft.qmd").write_text("draft")

    assert load_sources(root) == SOURCES


def test_manifest_and_files_must_agree(root: Path) -> None:
    (root / "paths" / "two.qmd").rename(root / "paths" / "three.qmd")

    with pytest.raises(CurriculumError) as caught:
        load_sources(root)

    assert len(caught.value.problems) == 2
    assert "paths/two.qmd does not exist" in caught.value.problems[0]
    assert "paths/three.qmd is not in" in caught.value.problems[1]


def test_code_must_be_python(root: Path) -> None:
    (root / "paths" / "two.qmd").write_text("```{r}\nmean(x)\n```\n")

    with pytest.raises(CurriculumError, match="lessons use Python"):
        load_sources(root)


def test_invalid_manifests_are_explained(root: Path) -> None:
    (root / MANIFEST_NAME).write_text(MANIFEST.replace("key: two", "key: one"))

    with pytest.raises(CurriculumError, match="duplicate lesson key: one"):
        load_sources(root)


def test_revision_contains_only_what_lessons_use(root: Path) -> None:
    (root / "html/paths/one.html").write_text(
        '<body><img src="one_files/plot.png" alt="Plot">'
        '<p><a href="../resources/data.csv">data</a></p></body>'
    )
    (root / "html/paths/one_files/unused.js").write_text("alert(1)")
    (root / "resources" / "read.csv").write_text("a\n")
    (root / "resources" / "unused.csv").write_text("a\n")
    (root / "paths" / "two.qmd").write_text(
        'read("resources/read.csv"); read("resources/none.csv")'
    )
    output = root / "revision"

    count = assemble(root, root / "html", output, SOURCES)

    files = {file.relative_to(output).as_posix() for file in output.rglob("*") if file.is_file()}
    assert files == {
        MANIFEST_NAME,
        "publication.json",
        "paths/one.html",
        "paths/two.html",
        "paths/one_files/plot.png",
        "resources/data.csv",
        "resources/read.csv",
    }
    assert count == len(files)
    publication = Publication.model_validate_json((output / "publication.json").read_bytes())
    assert publication.manifest_sha256 == sha256((output / MANIFEST_NAME).read_bytes())
    for lesson in publication.lessons.values():
        assert lesson.sha256 == sha256((output / lesson.path).read_bytes())


def test_about_page_is_published_with_the_lessons(root: Path) -> None:
    (root / "about.qmd").write_text("about")
    (root / "html/about.html").write_text('<body><p><a href="paths/one.qmd">Start</a></p></body>')
    output = root / "revision"

    assemble(root, root / "html", output, SOURCES)

    publication = Publication.model_validate_json((output / "publication.json").read_bytes())
    assert publication.about is not None
    assert publication.about.path == "about.html"
    assert publication.about.sha256 == sha256((output / "about.html").read_bytes())
    assert publication.lessons.keys() == SOURCES.keys()


def test_mistakes_in_the_about_page_are_reported(root: Path) -> None:
    (root / "about.qmd").write_text("about")
    (root / "html/about.html").write_text('<body><p>x</p><img src="me.png"></body>')

    with pytest.raises(CurriculumError, match=r"about\.qmd: an image has no description"):
        assemble(root, root / "html", root / "revision", SOURCES)


def test_every_problem_is_reported_and_nothing_is_written(root: Path) -> None:
    (root / "html/paths/one.html").write_text('<p>x</p><img src="gone.png" alt="Gone">')
    (root / "html/paths/two.html").unlink()

    with pytest.raises(CurriculumError) as caught:
        assemble(root, root / "html", root / "revision", SOURCES)

    assert caught.value.problems == [
        "paths/one.qmd: refers to a file that does not exist: paths/gone.png",
        "paths/two.qmd: was not rendered",
    ]
    assert not (root / "revision").exists()


def test_plotly_charts_become_data(monkeypatch: pytest.MonkeyPatch) -> None:
    # Undone after the test, because the script replaces Plotly's own renderers.
    monkeypatch.setattr(pio.renderers, "_renderers", dict(pio.renderers._renderers))
    runpy.run_path(str(ROOT / "tools/ipython/profile_default/startup/plotly_data.py"))
    figure = go.Figure(go.Scatter(x=[1, 2], y=[3, 4], text=["</script>", "b"]))
    figure.update_layout(title='Sales & "costs"')

    html = pio.renderers["notebook_connected"].to_mimebundle(figure.to_dict())["text/html"]

    assert 'aria-label="Sales &amp; &quot;costs&quot;"' in html
    assert html.count("</script>") == 1
    data = html.split('<script type="application/json">')[1].split("</script>")[0]
    assert json.loads(data)["data"][0]["text"] == ["</script>", "b"]


def test_this_curriculum_is_valid() -> None:
    assert load_sources(ROOT)


@pytest.mark.skipif(shutil.which("quarto") is None, reason="Quarto is not installed")
def test_callouts_become_plain_html(tmp_path: Path) -> None:
    shutil.copy(ROOT / "_quarto.yml", tmp_path)
    shutil.copytree(ROOT / "tools/quarto", tmp_path / "tools/quarto")
    (tmp_path / "paths").mkdir()
    (tmp_path / "paths/a.qmd").write_text(
        "::: {.callout-tip collapse='true'}\n## Is a < b?\nHidden *text*\n:::\n\n"
        "::: {.callout-note}\nShown\n:::\n"
    )
    quarto = shutil.which("quarto") or ""
    subprocess.run([quarto, "render", "--quiet"], cwd=tmp_path, check=True)  # noqa: S603

    html = (tmp_path / "_build/html/paths/a.html").read_text(encoding="utf-8")

    assert '<details class="callout callout-tip"><summary>Is a &lt; b?</summary>' in html
    assert "<em>text</em>" in html
    assert '<div class="callout callout-note"><p class="callout-title">Note</p>' in html
    assert "<script" not in html
