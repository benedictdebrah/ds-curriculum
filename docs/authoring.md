# Authoring guide

A lesson is a Quarto file: Markdown with Python code that runs when the lesson is built. This guide
shows what lessons can contain. [CONTRIBUTING.md](../CONTRIBUTING.md) explains how to propose one.

## Text

Start with a concrete question, then explain the idea before calculating anything. Do not repeat the
title or objectives: the platform shows them above the text. Begin headings at the second level, `##`.

Write formulas in LaTeX, as `$\bar{x}$` within a sentence or between `$$` lines on their own.

## Code

````markdown
```{python}
prices = [210, 225, 900]
print(sum(prices) / len(prices))
```
````

- The code and its output both appear in the lesson. Say how to read the output.
- All cells in a lesson share their variables. Lessons do not share anything with each other.
- Code runs from the top of the repository, so read data with `pd.read_csv("resources/faithful.csv")`.
- Keep lines under 72 characters, so that they fit on the page.
- Give random numbers a seed, as in `np.random.default_rng(1)`, or the text will not match the output.
- An error stops the build. To show one on purpose, start the cell with `#| error: true`.
- `#| echo: false` hides the code and `#| output: false` hides the output.

Learners can edit and run each cell on the platform, where Python runs in their browser:

- They can import NumPy, pandas, Matplotlib, Plotly, SciPy and Python's own modules. Add other packages
  with `uv add` only if you must: the lesson will build, but learners cannot run that code.
- Data files need to be in `resources/`, with their path written out in the code.
- They cannot see cells with `echo: false`, so later cells must not depend on them.
- Programs that take more than a few seconds on your computer take much longer in a browser.

## Charts and images

Describe every image in words, for people who cannot see it:

````markdown
```{python}
#| fig-alt: "Bar chart of sales by month. Sales double between May and June."
ax.bar(months, sales)
plt.show()
```

![Diagram of a box plot and its parts](../../../../assets/box-plot.png)
````

Plotly charts are interactive on the platform. Give each one a title, which also describes it to
screen readers. Other interactive widgets do not work, because lessons cannot run scripts.

## Boxes

```markdown
::: {.callout-note}
## A short title
Something worth knowing.
:::
```

Use `callout-note` or `callout-tip` for extra information, and `callout-warning` or `callout-important`
for mistakes to avoid. With `{.callout-tip collapse="true"}`, the box stays closed until the reader
opens it. Use that for solutions.

## Data and links

Put data in `resources/` as CSV and add it to the [list of sources](../resources/README.md). Use
relative links for data and other lessons, such as `[Measures of Spread](lesson-02.qmd)`.

## The manifest

[`curriculum_manifest.yaml`](../curriculum_manifest.yaml) decides which lessons exist and in what order:

```yaml
- key: frequency-tables
  slug: frequency-tables
  title: Frequency Tables
  source: paths/foundations/statistics/section-02/lesson-01.qmd
  learning_objectives:
    - Count the values of a categorical variable.
  prerequisites: [mean-and-median]
  estimated_minutes: 40
```

`key` is permanent, because learners' progress is attached to it. Never change it or give it to another
lesson. `slug` is the web address, so changing it breaks links from other sites. Everything else can
change at any time. `learning_objectives`, `prerequisites` and `estimated_minutes` are optional.

| To | Do this |
|---|---|
| Correct a lesson | Edit its file |
| Reorder lessons | Reorder them in the manifest |
| Move or rename a file | Change `source` too |
| Retire a lesson | Remove it from the manifest, and delete its file or start the name with `_`. Progress is kept. |
| Bring a lesson back | List it again with the same `key` |
| Add a project | Add `is_project: true`. Learners can then submit a link to their solution. |

A project should say what to hand in and how learners can check their own work.
