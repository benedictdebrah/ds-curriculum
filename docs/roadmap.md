# Roadmap

The curriculum follows the topics of
[From Data to Models with R](https://gianluca-sottile.github.io/An-R-Tutorial-for-Beginners/learning-path.html)
by Gianluca Sottile (University of Palermo, CC BY-SA 4.0), taught with Python instead of R. The numbers
are those of the R lessons. The right-hand column suggests what to use in Python.

Everything without a link is open. [CONTRIBUTING.md](../CONTRIBUTING.md) explains how to take a topic
and how to credit the original.

## Level 1: Python foundations

| R lesson | Topic | In Python |
|---|---|---|
| 01 | What is Python? | Python, uv, notebooks |
| 02–03 | First steps, data types and operators | [Values and Variables](../paths/foundations/python/section-01/lesson-01.qmd) covers part of this |
| 04 | Sequences of values | Lists, NumPy arrays |
| 05 | Matrices | NumPy |
| 06 | Types of variables | pandas `Categorical` |
| 07 | Collections | Lists, tuples, dictionaries |
| 08 | Data frames | pandas |
| 09 | Data manipulation | `loc`, `query`, `assign`, `sort_values` |
| 10 | Grouped summaries | `groupby`, `agg` |
| 11 | Joining tables | `merge` |
| 12 | Tidy data and reshaping | `melt`, `pivot_table` |
| 13 | Text, categories and dates | `.str`, `.cat`, `.dt` |
| 14 | Writing functions | `def` |
| 15 | Conditionals | `if`, `numpy.where`, `numpy.select` |
| 16 | Loops | `for`, `while` |
| 17 | Applying functions to many values | Comprehensions, `map`, vectorized operations |
| 18 | Importing data | `read_csv`, `read_excel` |
| 19 | Exporting data and results | `to_csv`, `savefig` |
| 20 | Missing data | `isna`, `dropna`, `fillna`, scikit-learn imputers |

## Level 2: Describe and explore

| R lesson | Topic | In Python |
|---|---|---|
| 21 | Frequency tables | `value_counts`, `crosstab`, `cut` |
| 22 | Summary statistics | [Mean and Median](../paths/foundations/statistics/section-01/lesson-01.qmd), [Measures of Spread](../paths/foundations/statistics/section-01/lesson-02.qmd) |
| 23 | Describing two variables | `groupby`, `crosstab` |
| 24 | Building a chart | Matplotlib, Plotly |
| 25 | Plotting distributions | Histograms, box plots, density plots |
| 26 | Plotting categorical data | Bar charts |
| 27 | Correlation | `corr`, scatter plots |

## Level 3: Uncertainty and inference

| R lesson | Topic | In Python |
|---|---|---|
| 28 | Randomness and simulation | `numpy.random.default_rng` |
| 29 | Probability distributions | `scipy.stats` |
| 30 | Sampling distributions | NumPy simulation |
| 31 | The bootstrap | `scipy.stats.bootstrap` |
| 32 | Confidence intervals | `scipy.stats`, statsmodels |
| 33 | The logic of hypothesis testing | Simulation, `scipy.stats` |
| 34 | t-tests: comparing means | `scipy.stats.ttest_ind`, `ttest_rel` |
| 35 | Proportions and chi-square tests | `scipy.stats.chi2_contingency` |
| 36 | Non-parametric tests | `scipy.stats.mannwhitneyu`, `wilcoxon`, `kruskal` |
| 37 | Analysis of variance | statsmodels `anova_lm` |
| 37b | Study design and causal questions | No special tools |

## Level 4: Models and learning

| R lesson | Topic | In Python |
|---|---|---|
| 38–39 | Simple and multiple regression | statsmodels `ols` |
| 40 | Model selection and validation | statsmodels, scikit-learn |
| 40b | Likelihood: how models are fitted | `scipy.optimize` |
| 41–42 | Logistic and Poisson regression | statsmodels `glm` |
| 43 | Ridge, lasso and elastic net | scikit-learn |
| 43b | Quantile regression | statsmodels `quantreg` |
| 43c | Splines and additive models | scikit-learn `SplineTransformer`, statsmodels `GLMGam` |
| 43d | Mixed models | statsmodels `mixedlm` |
| 43e | Survival analysis | lifelines |
| 44 | The machine-learning workflow | scikit-learn `Pipeline` |
| 45–48 | Trees, forests, boosting, support vector machines | scikit-learn |
| 49 | Comparing and choosing models | scikit-learn `cross_validate` |
| 50–51 | Principal components and factor analysis | scikit-learn `PCA`, `FactorAnalysis` |
| 52 | Correspondence analysis | prince |
| 53–54 | Multidimensional scaling, t-SNE and UMAP (optional) | scikit-learn, umap-learn |
| 55–58 | Clustering, k-means, hierarchical, DBSCAN | scikit-learn, SciPy |
| 59–60 | Gaussian mixtures, spectral clustering | scikit-learn |
| 61–66 | Deep learning (optional) | PyTorch or Keras, to be decided |
| 67 | Capstone project | [Summarize a Dataset](../paths/foundations/statistics/section-01/project-01.qmd) is a first, smaller project |
