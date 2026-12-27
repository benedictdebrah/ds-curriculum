# Lessons of The Free Data Science School

Lessons for an open-source, self-paced data science learning platform. The web application lives in
the separate `ds-platform` repository.

```text
curriculum_manifest.yaml   Paths, courses, sections and lessons, in the order learners see them
about.qmd                  The About page
paths/                     Lessons, written in Quarto
resources/                 Datasets used by lessons
docs/                      Guides for authors
tools/                     Builds and publishes the lessons
```

Lessons use Python. Topics follow the open course
[From Data to Models with R](https://gianluca-sottile.github.io/An-R-Tutorial-for-Beginners/) by
Gianluca Sottile.

| Guide | Contents |
|---|---|
| [Updating the website](docs/updating.md) | Change text on GitHub, without installing anything |
| [Contributing](CONTRIBUTING.md) | Fix or add a lesson |
| [Authoring](docs/authoring.md) | What lessons can contain, and how the manifest works |
| [Publishing](docs/publishing.md) | Set up GitHub, publish locally and solve problems |
| [Roadmap](docs/roadmap.md) | Topics that exist and topics that are open |

Anyone can help. Small corrections need no installation: edit the file on GitHub and propose the
change. Once it reaches `main`, it is published without further steps.

## Work on lessons

You need [uv](https://docs.astral.sh/uv/) and [Quarto](https://quarto.org) 1.11.

```sh
uv sync
uv run quarto preview paths/foundations/python/section-01/lesson-01.qmd
```

To build and check everything, clone `ds-platform` next to this repository, because the manifest is
checked with the platform's own rules. Then run:

```sh
uv run python -m tools.build
```

Test the tools with `uv run pytest`, `uv run ruff check .` and `uv run mypy`.
## License

Lessons are shared under [CC BY-SA 4.0](LICENSE). Code in `tools/` and `tests/` is available under the
[MIT license](LICENSE-CODE). [resources/README.md](resources/README.md) lists where datasets come from.
