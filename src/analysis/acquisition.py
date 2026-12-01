"""Descriptive acquisition time comparisons."""
import pandas as pd
from src.metrics import calculate_acquisition_time, calculate_time_pressure_index, calculate_remaining_time


def _group(df, column):
    if column not in df or "tiempo_fila_min" not in df:
        return pd.DataFrame(columns=[column, "n", "mean", "median"])
    return (df.dropna(subset=[column, "tiempo_fila_min"])
            .groupby(column, dropna=True)["tiempo_fila_min"]
            .agg(n="size", mean="mean", median="median").reset_index())


def get_waiting_time_by_schedule(df):
    return _group(df, "hora_almuerzo")


def get_waiting_time_by_establishment(df):
    return _group(df, "establecimiento_frecuente")


def analyze_acquisition(df):
    series = {"total": calculate_acquisition_time(df), "pressure": calculate_time_pressure_index(df), "remaining": calculate_remaining_time(df)}
    if "tiempo_fila_min" in df:
        series["queue"] = pd.to_numeric(df["tiempo_fila_min"], errors="coerce")
    return {"n": len(df), "statistics": {name: values.describe(percentiles=[.25, .5, .75, .9]).to_dict() for name, values in series.items()},
            "by_schedule": get_waiting_time_by_schedule(df), "by_establishment": get_waiting_time_by_establishment(df)}
