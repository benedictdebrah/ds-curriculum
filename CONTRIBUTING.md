# Contributing

Corrections, clearer explanations and new lessons are all welcome. Lessons are plain text files, and
every change is checked automatically before it goes online.

## Fix something small

No installation needed:

1. Choose **Edit this lesson** at the bottom of a lesson, or open its file on GitHub and select the
   pencil.
2. Make the change. GitHub creates your own copy if you need one.
3. Propose it as a pull request.

If you are not sure how to fix a mistake, open an issue instead.

## Work on your own computer

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and
[Quarto](https://quarto.org/docs/get-started/) 1.11, copy this repository, then run:

```sh
uv sync
uv run quarto preview paths/foundations/python/section-01/lesson-01.qmd
```

The preview updates when you save. It has no styling, which the platform adds.

## Add a lesson

1. Pick a topic from the [roadmap](docs/roadmap.md) and open an issue, so that nobody else starts it.
2. Copy [`paths/_template.qmd`](paths/_template.qmd) into the right section folder, under a new name
   such as `lesson-03.qmd`. Preview it while you write.
3. List it in [`curriculum_manifest.yaml`](curriculum_manifest.yaml) with a new `key`.

The [authoring guide](docs/authoring.md) explains code, charts, boxes, data and the manifest.

To put a draft in the repository without publishing it, start its file name with `_` and leave it out
of the manifest. Quarto cannot preview it until you remove the `_`.

## Rules for lessons

These are checked automatically:

- Code is Python and runs without errors.
- Every image has a description, and every Plotly chart has a title.
- Links lead to lessons and files that exist.
- There are no scripts or widgets, except Plotly charts.

Reviewers also look for these:

- The lesson starts from a concrete problem and explains before it calculates.
- The text says how to read each result, and matches it.
- Practice questions have solutions in a collapsible box.
- New datasets are listed in [`resources/README.md`](resources/README.md) with their source and license.
## Using other people's material

Only use material whose license allows it, and say where it comes from. The
[roadmap](docs/roadmap.md) follows Gianluca Sottile's R course, which shares our license, CC BY-SA 4.0.
If you adapt its text, exercises or figures, end the lesson with:

```markdown
*Adapted from [Frequency tables](https://gianluca-sottile.github.io/An-R-Tutorial-for-Beginners/lessons/05-descriptive/21-frequency-tables.html)
by Gianluca Sottile, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Rewritten for
Python.*
```

By contributing, you agree to share lessons under [CC BY-SA 4.0](LICENSE) and code in `tools/` and
`tests/` under the [MIT license](LICENSE-CODE).
