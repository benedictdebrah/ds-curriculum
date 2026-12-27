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
3. Add it to [`curriculum_manifest.yaml`](curriculum_manifest.yaml):

   ```yaml
   - key: frequency-tables        # Permanent. Learners' progress is attached to it.
     slug: frequency-tables       # Used in the web address
     title: Frequency Tables
     source: paths/foundations/statistics/section-01/lesson-03.qmd
     learning_objectives:
       - Count the values of a categorical variable.
     prerequisites: [mean-and-median]   # Optional: keys of other lessons
     estimated_minutes: 40              # Optional
   ```

To put a draft in the repository without publishing it, start its file name with `_` and leave it out
of the manifest. Quarto cannot preview it until you remove the `_`.

Moving a lesson, renaming it or changing its text is always safe. Never change a `key`.

## Rules for lessons

The first four are checked automatically.

- Code is Python and must run without errors, from the top of the repository. Read data with paths
  such as `resources/data.csv`.
- Every image needs a description. For plots, use the cell option `fig-alt`.
- Every Plotly chart needs a title, which also describes it to screen readers. Other interactive
  widgets do not work.
- Link to lessons and files with relative paths. Images and CSV files can be linked.
- Do not repeat the lesson's title or objectives in its text. They come from the manifest.
- Start from a concrete problem, explain before you calculate, and say how to read the result.
- Put solutions in a collapsible callout, as in the template.

Add Python packages with `uv add`. Put datasets in `resources/`, and record their source and license in
the table in [`resources/README.md`](resources/README.md).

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
