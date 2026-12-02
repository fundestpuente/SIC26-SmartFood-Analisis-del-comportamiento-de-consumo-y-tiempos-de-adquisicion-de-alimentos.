import pandas as pd
from src.analysis.consumption import (
    distribution, get_budget_statistics, get_establishment_by_faculty,
)


def test_distribution_denominator(sample):
    sample.loc[1, "establecimiento_frecuente"] = pd.NA
    table = distribution(sample, "establecimiento_frecuente")
    assert table.loc[0, "count"] == 1
    assert table.loc[0, "percent"] == 100


def test_budget(sample):
    assert get_budget_statistics(sample) == {"n": 2, "mean": 4, "median": 4, "min": 3, "max": 5}


def test_establishment_by_faculty_uses_denominator_per_faculty():
    df = pd.DataFrame({
        "facultad": ["A", "A", "A", "B", "B"],
        "establecimiento_frecuente": ["X", "X", "Y", "X", None],
    })
    t = get_establishment_by_faculty(df)
    a_x = t[(t.facultad == "A") & (t.establecimiento_frecuente == "X")].iloc[0]
    b_x = t[(t.facultad == "B") & (t.establecimiento_frecuente == "X")].iloc[0]
    assert a_x["count"] == 2 and a_x["n_facultad"] == 3
    assert round(a_x["percent"], 2) == 66.67
    assert b_x["n_facultad"] == 1 and b_x["percent"] == 100  # el vacío no cuenta


def test_establishment_by_faculty_missing_columns_returns_empty():
    t = get_establishment_by_faculty(pd.DataFrame({"otra": [1]}))
    assert t.empty


def test_distribution_empty_category_and_missing_column():
    assert distribution(pd.DataFrame({"c": [None, None]}), "c").empty
    assert distribution(pd.DataFrame(), "c").empty


def test_budget_statistics_ignores_invalid_and_handles_missing():
    df = pd.DataFrame({"presupuesto_usd": ["2", "x", 4, None]})
    stats = get_budget_statistics(df)
    assert stats["n"] == 2 and stats["mean"] == 3
    assert get_budget_statistics(pd.DataFrame())["n"] == 0