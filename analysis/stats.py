"""Exploratory tests for the report. With so few sessions, report n and the effect size
(median change, ρ) next to p, and no strong conclusions."""
import math

import pandas as pd
from scipy.stats import spearmanr, wilcoxon


def pairs_of(x, y):
    return pd.concat([x, y], axis=1).dropna()


def row(test, pairs, statistic=math.nan, p=math.nan, change=math.nan):
    return {"test": test, "n": len(pairs), "statistic": statistic, "p": p, "median_change": change}


def paired_change(test, before, after):
    """Wilcoxon signed-rank test, with the median change (after − before)."""
    pairs = pairs_of(before, after)
    differences = pairs.iloc[:, 1] - pairs.iloc[:, 0]
    if not differences.any():  # no pairs, or no change at all: nothing to test
        return row(test, pairs, change=differences.median())
    result = wilcoxon(pairs.iloc[:, 0], pairs.iloc[:, 1])
    return row(test, pairs, result.statistic, result.pvalue, differences.median())


def correlation(test, x, y):
    """Spearman's ρ (needs at least 3 pairs)."""
    pairs = pairs_of(x, y)
    if len(pairs) < 3:
        return row(test, pairs)
    rho, p = spearmanr(pairs.iloc[:, 0], pairs.iloc[:, 1])
    return row(test, pairs, rho, p)
