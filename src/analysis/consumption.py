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
    values = pd.to_numeric(df.get("presupuesto_usd", pd.Series(dtype=float)), errors="coerce").dropna()
    return {"n": len(values), "mean": values.mean(), "median": values.median()}


def get_consumption_frequency(df):
    return distribution(df, "dias_compra_alimentos")


def get_queue_decisions(df):
    return distribution(df, "decision_ante_fila")


def analyze_consumption(df):
    fields = ["facultad", "establecimiento_frecuente", "hora_almuerzo", "metodo_pago", "decision_ante_fila", "dias_compra_alimentos"]
    return {"n": len(df), "budget": get_budget_statistics(df), "distributions": {name: distribution(df, name) for name in fields}}
