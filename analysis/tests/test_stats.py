import math

import pandas as pd
import pytest

from analysis import stats


def test_paired_change_reports_n_median_change_and_p():
    before, after = pd.Series([3, 4, 5, 2, 3, 4]), pd.Series([5, 6, 6, 4, 5, 7])
    result = stats.paired_change("KSS", before, after)
    assert result["n"] == 6 and result["median_change"] == 2 and result["p"] < 0.05


def test_no_change_at_all_gives_no_p_value():
    same = pd.Series([3, 3, 3])
    assert math.isnan(stats.paired_change("KSS", same, same)["p"])


def test_missing_values_are_left_out():
    assert stats.paired_change("KSS", pd.Series([3, None, 4]), pd.Series([4, 5, None]))["n"] == 1


def test_spearman_needs_three_pairs():
    assert math.isnan(stats.correlation("x", pd.Series([1, 2]), pd.Series([2, 3]))["statistic"])
    rho = stats.correlation("x", pd.Series([1, 2, 3]), pd.Series([2, 4, 9]))["statistic"]
    assert rho == pytest.approx(1.0)
