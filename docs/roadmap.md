# Roadmap

The curriculum follows the topics of
[From Data to Models with R](https://gianluca-sottile.github.io/An-R-Tutorial-for-Beginners/learning-path.html)
by Gianluca Sottile (University of Palermo, CC BY-SA 4.0), taught with Python instead of R. The numbers
are those of the R lessons.

Levels 1 to 3 are complete, and each course has a project. Level 4 is open. Its last column suggests
what to use in Python. [CONTRIBUTING.md](../CONTRIBUTING.md) explains how to take a topic
and how to credit the original.

## Level 1: Python foundations

| R lesson | Topic | Lesson |
|---|---|---|
| 01 | What is Python? | [Getting Started with Python](../paths/foundations/python/section-01/lesson-01.qmd) |
| 02–03 | First steps, data types and operators | [Values and Variables](../paths/foundations/python/section-01/lesson-02.qmd) |
| 04 | Sequences of values | [Lists and Dictionaries](../paths/foundations/python/section-01/lesson-03.qmd), [Arrays](../paths/foundations/python/section-01/lesson-04.qmd) |
| 05 | Matrices | [Matrices](../paths/foundations/python/section-01/lesson-05.qmd) |
| 06 | Types of variables | [Types of Variables](../paths/foundations/data/section-01/lesson-06.qmd) |
| 07 | Collections | [Lists and Dictionaries](../paths/foundations/python/section-01/lesson-03.qmd) |
| 08 | Data frames | [Data Frames](../paths/foundations/data/section-01/lesson-01.qmd) |
| 09 | Data manipulation | [Choosing Rows and Adding Columns](../paths/foundations/data/section-01/lesson-02.qmd) |
| 10 | Grouped summaries | [Grouped Summaries](../paths/foundations/data/section-01/lesson-03.qmd) |
| 11 | Joining tables | [Joining Tables](../paths/foundations/data/section-01/lesson-04.qmd) |
| 12 | Tidy data and reshaping | [Tidy Data and Reshaping](../paths/foundations/data/section-01/lesson-05.qmd) |
| 13 | Text, categories and dates | [Text and Dates](../paths/foundations/data/section-01/lesson-07.qmd) |
| 14 | Writing functions | [Writing Functions](../paths/foundations/python/section-02/lesson-01.qmd) |
| 15 | Conditionals | [Conditions](../paths/foundations/python/section-02/lesson-02.qmd) |
| 16 | Loops | [Loops](../paths/foundations/python/section-02/lesson-03.qmd) |
| 17 | Applying functions to many values | [Applying Functions to Many Values](../paths/foundations/python/section-02/lesson-04.qmd) |
| 18 | Importing data | [Importing Data](../paths/foundations/data/section-02/lesson-01.qmd) |
| 19 | Exporting data and results | [Exporting Data and Results](../paths/foundations/data/section-02/lesson-02.qmd) |
| 20 | Missing data | [Missing Data](../paths/foundations/data/section-02/lesson-03.qmd) |

## Level 2: Describe and explore

| R lesson | Topic | Lesson |
|---|---|---|
| 21 | Frequency tables | [Frequency Tables](../paths/foundations/statistics/section-02/lesson-01.qmd) |
| 22 | Summary statistics | [Mean and Median](../paths/foundations/statistics/section-01/lesson-01.qmd), [Measures of Spread](../paths/foundations/statistics/section-01/lesson-02.qmd) |
| 23 | Describing two variables | [Describing Two Variables](../paths/foundations/statistics/section-02/lesson-02.qmd) |
| 24 | Building a chart | [Building a Chart](../paths/foundations/visualization/section-01/lesson-01.qmd) |
| 25 | Plotting distributions | [Plotting Distributions](../paths/foundations/visualization/section-01/lesson-02.qmd) |
| 26 | Plotting categorical data | [Plotting Categories](../paths/foundations/visualization/section-01/lesson-03.qmd) |
| 27 | Correlation | [Correlation](../paths/foundations/visualization/section-01/lesson-04.qmd) |

## Level 3: Uncertainty and inference

| R lesson | Topic | Lesson |
|---|---|---|
| 28 | Randomness and simulation | [Randomness and Simulation](../paths/foundations/inference/section-01/lesson-01.qmd) |
| 29 | Probability distributions | [Probability Distributions](../paths/foundations/inference/section-01/lesson-02.qmd) |
| 30 | Sampling distributions | [Sampling Distributions](../paths/foundations/inference/section-01/lesson-03.qmd) |
| 31 | The bootstrap | [The Bootstrap](../paths/foundations/inference/section-01/lesson-04.qmd) |
| 32 | Confidence intervals | [Confidence Intervals](../paths/foundations/inference/section-01/lesson-05.qmd) |
| 33 | The logic of hypothesis testing | [The Logic of Hypothesis Testing](../paths/foundations/inference/section-02/lesson-01.qmd) |
| 34 | t-tests: comparing means | [Comparing Means](../paths/foundations/inference/section-02/lesson-02.qmd) |
| 35 | Proportions and chi-square tests | [Comparing Shares](../paths/foundations/inference/section-02/lesson-03.qmd) |
| 36 | Non-parametric tests | [Rank Tests](../paths/foundations/inference/section-02/lesson-04.qmd) |
| 37 | Analysis of variance | [Analysis of Variance](../paths/foundations/inference/section-02/lesson-05.qmd) |
| 37b | Study design and causal questions | [Study Design and Causes](../paths/foundations/inference/section-02/lesson-06.qmd) |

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
| 67 | Capstone project | The projects of the earlier levels lead up to it |
