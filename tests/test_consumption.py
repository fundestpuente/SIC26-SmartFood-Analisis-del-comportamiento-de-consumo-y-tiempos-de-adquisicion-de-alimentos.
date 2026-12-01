import pandas as pd
from src.analysis.consumption import distribution, get_budget_statistics


def test_distribution_denominator(sample):
    sample.loc[1, "establecimiento_frecuente"] = pd.NA
    table = distribution(sample, "establecimiento_frecuente")
    assert table.loc[0, "count"] == 1
    assert table.loc[0, "percent"] == 100


def test_budget(sample):
    assert get_budget_statistics(sample) == {"n": 2, "mean": 4, "median": 4}
