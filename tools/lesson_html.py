"""Checks a rendered lesson and finds the files it needs."""

import re
from collections.abc import Collection
from dataclasses import dataclass, field
from html.parser import HTMLParser
from posixpath import dirname, join, normpath, splitext
from urllib.parse import unquote, urlsplit

from tools.common import CONTENT_TYPES
from tools.platform_schema import SEGMENT

_BODY = re.compile(r"<body[^>]*>(.*)</body>", re.DOTALL)
_PATH = re.compile(rf"({SEGMENT}/)*{SEGMENT}")

FORBIDDEN_TAGS = frozenset(
    {"base", "embed", "form", "frame", "iframe", "link", "meta", "object", "title"}
)
LINK_SCHEMES = frozenset({"", "https", "http", "mailto"})
CHART_TYPE = "application/json"
# Used by the platform's own page elements.
RESERVED_ID = "app-"


@dataclass
class CheckedLesson:
    """The lesson's HTML, with the files it refers to and the problems found in it."""

    html: str
    assets: set[str] = field(default_factory=set)
    problems: list[str] = field(default_factory=list)


def check_lesson(page: str, path: str, lessons: Collection[str]) -> CheckedLesson:
    """Take the lesson out of a rendered page and check it.

    ``path`` is the page's location in the repository, and ``lessons`` the locations of all pages.
    """
    body = _BODY.search(page)
    lesson = CheckedLesson(html=(body[1] if body else page).strip() + "\n")
    checker = _Checker(lesson, path, lessons)
    checker.feed(lesson.html)
    checker.close()
    if not checker.has_text:
        lesson.problems.append("the lesson is empty")
    # The same mistake often repeats.
    lesson.problems = list(dict.fromkeys(lesson.problems))
    return lesson


class _Checker(HTMLParser):
    def __init__(self, lesson: CheckedLesson, path: str, lessons: Collection[str]) -> None:
        super().__init__()
        self.has_text = False
        self._lesson = lesson
        self._folder = dirname(path)
        self._lessons = lessons

    def _report(self, problem: str) -> None:
        self._lesson.problems.append(problem)

    def handle_data(self, data: str) -> None:
        self.has_text = self.has_text or bool(data.strip())

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = {name: value or "" for name, value in attrs}
        if tag == "script" and attributes.get("type") != CHART_TYPE:
            self._report("contains a script, which the platform blocks. HTML widgets do not work")
        if tag in FORBIDDEN_TAGS:
            self._report(f"contains a <{tag}> element, which is not allowed")
        if handler := next((name for name in attributes if name.startswith("on")), None):
            self._report(f"contains a script in the attribute {handler}")
        if attributes.get("id", "").startswith(RESERVED_ID):
            self._report(f'the id "{attributes["id"]}" is reserved: do not start ids with "app-"')
        if "data-plotly" in attributes and not attributes.get("aria-label"):
            self._report("an interactive chart has no title. Its title describes it to everyone")
        if tag == "img":
            source = attributes.get("src", "")
            if not attributes.get("alt"):
                self._report(f"an image has no description. Add fig-alt or alt text: {source[:80]}")
            self._check_image(source)
        elif tag == "a" and "href" in attributes:
            self._check_link(attributes["href"])

    def _check_image(self, source: str) -> None:
        parts = urlsplit(source)
        if parts.scheme == "data":
            return
        if parts.scheme or parts.netloc:
            self._report(f"an image is on another site. Add it to this repository: {source}")
            return
        self._add_asset(source, parts.path)

    def _check_link(self, target: str) -> None:
        try:
            parts = urlsplit(target)
        except ValueError:
            self._report(f"a link is not a valid address: {target}")
            return
        if parts.scheme not in LINK_SCHEMES:
            self._report(f"a link uses {parts.scheme}:, which is not allowed: {target}")
        elif not parts.scheme and not parts.netloc and parts.path:
            self._add_asset(target, parts.path)

    def _add_asset(self, target: str, path: str) -> None:
        """Record a file in this repository, or check a link to another lesson."""
        if path.startswith("/"):
            self._report(f"use a path relative to the lesson: {target}")
            return
        file = normpath(join(self._folder, unquote(path)))
        stem, suffix = splitext(file)
        if suffix in (".html", ".qmd"):
            if f"{stem}.html" not in self._lessons:
                self._report(f"links to a lesson that is not in the manifest: {target}")
        elif suffix.lower() not in CONTENT_TYPES:
            self._report(f"refers to a file type the platform does not serve: {target}")
        elif not _PATH.fullmatch(file):
            self._report(
                f"use only letters, digits, dots, hyphens and underscores in file names: {target}"
            )
        else:
            self._lesson.assets.add(file)
