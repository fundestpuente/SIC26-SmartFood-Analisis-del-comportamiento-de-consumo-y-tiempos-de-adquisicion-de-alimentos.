"""Consumption summaries; every percentage uses valid responses."""
import pandas as pd


def distribution(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if column not in df:
        return pd.DataFrame(columns=[column, "count", "percent"])
    counts = df[column].dropna().value_counts().rename_axis(column).reset_index(name="count")
    counts["percent"] = counts["count"] / counts["count"].sum() * 100 if len(counts) else pd.Series(dtype=float)
    return counts


def get_establishment_preferences(df):
    return distribution(df, "establecimiento_frecuente")


def get_budget_statistics(df):
    empty = {"n": 0, "mean": None, "median": None, "min": None, "max": None}
    if "presupuesto_usd" not in df:
        return empty
    values = pd.to_numeric(df["presupuesto_usd"], errors="coerce").dropna()
    if values.empty:
        return empty
    return {"n": len(values), "mean": values.mean(), "median": values.median(),
            "min": values.min(), "max": values.max()}


def get_consumption_frequency(df):
    return distribution(df, "dias_compra_alimentos")


def get_queue_decisions(df):
    return distribution(df, "decision_ante_fila")


def analyze_consumption(df):
    fields = ["facultad", "establecimiento_frecuente", "hora_almuerzo", "metodo_pago", "decision_ante_fila", "dias_compra_alimentos"]
    return {"n": len(df), "budget": get_budget_statistics(df), "distributions": {name: distribution(df, name) for name in fields}}


def get_establishment_by_faculty(df):
    cols = ["facultad", "establecimiento_frecuente"]
    if not all(c in df for c in cols):
        return pd.DataFrame(columns=cols + ["count", "n_facultad", "percent"])
    valid = df[cols].dropna()
    table = valid.groupby(cols).size().reset_index(name="count")
    table["n_facultad"] = table.groupby("facultad")["count"].transform("sum")
    table["percent"] = table["count"] / table["n_facultad"] * 100
    return table