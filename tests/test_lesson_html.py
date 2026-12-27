import pytest

from tools.lesson_html import check_lesson

PATH = "paths/stats/lesson-01.html"
LESSONS = [PATH, "paths/stats/lesson-02.html"]


def problems(html: str) -> list[str]:
    return check_lesson(html, PATH, LESSONS).problems


def test_only_the_body_is_kept() -> None:
    page = '<html><head><title>x</title></head><body class="a">\n<p>Hi</p>\n</body></html>'

    lesson = check_lesson(page, PATH, LESSONS)

    assert lesson.html == "<p>Hi</p>\n"
    assert lesson.problems == []


def test_files_are_collected_relative_to_the_lesson() -> None:
    lesson = check_lesson(
        '<img src="lesson-01_files/plot.png" alt="Plot">'
        '<a href="../../resources/data.csv?x=1#y">data</a> <a href="lesson-02.html#mean">next</a>'
        '<a href="lesson-02.qmd">source</a><a href="#top">top</a>'
        '<a href="https://example.org/a.pdf">site</a>'
        '<img alt="Dot" src="data:image/png;base64,AA">',
        PATH,
        LESSONS,
    )

    assert lesson.problems == []
    assert lesson.assets == {"paths/stats/lesson-01_files/plot.png", "resources/data.csv"}


@pytest.mark.parametrize(
    ("html", "problem"),
    [
        ("", "empty"),
        ("<script>alert(1)</script>", "contains a script"),
        ('<script src="x.js"></script>', "contains a script"),
        ('<p onclick="alert(1)">x</p>', "attribute onclick"),
        ('<iframe src="https://example.org"></iframe>', "<iframe>"),
        ('<h2 id="app-main">x</h2>', "reserved"),
        ('<div data-plotly aria-label=""></div>', "no title"),
        ('<img src="a.png">', "no description"),
        ('<img src="https://example.org/a.png" alt="A">', "another site"),
        ('<img src="/a.png" alt="A">', "relative to the lesson"),
        ('<img src="my%20plot.png" alt="A">', "letters, digits"),
        ('<img src="../../../a.png" alt="A">', "letters, digits"),
        ('<a href="javascript:alert(1)">x</a>', "javascript:"),
        ('<a href="lesson-99.qmd">x</a>', "not in the manifest"),
        ('<a href="notes.docx">x</a>', "does not serve"),
        ('<a href="http://[broken">x</a>', "not a valid address"),
    ],
)
def test_problems_are_reported(html: str, problem: str) -> None:
    assert any(problem in found for found in problems(html)), problems(html)


def test_charts_as_data_are_allowed() -> None:
    chart = (
        '<p>Chart</p><div data-plotly role="img" aria-label="Sales">'
        '<script type="application/json">{"data": []}</script></div>'
    )

    assert problems(chart) == []


def test_code_examples_are_not_mistaken_for_html() -> None:
    assert problems("<pre><code>&lt;script&gt; onclick=1</code></pre>") == []
