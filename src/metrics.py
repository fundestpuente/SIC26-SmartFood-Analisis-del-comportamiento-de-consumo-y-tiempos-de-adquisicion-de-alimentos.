"""Time indicators in minutes, with missing values preserved."""
import pandas as pd

PARTS = ["tiempo_desplazamiento_min", "tiempo_fila_min", "tiempo_entrega_min"]


def calculate_acquisition_time(df: pd.DataFrame) -> pd.Series:
    if not set(PARTS) <= set(df.columns):
        return pd.Series(float("nan"), index=df.index)
    return df[PARTS].apply(pd.to_numeric, errors="coerce").sum(axis=1, min_count=3)


def calculate_time_pressure_index(df: pd.DataFrame) -> pd.Series:
    total = calculate_acquisition_time(df)
    available = pd.to_numeric(df.get("tiempo_disponible_min", pd.Series(float("nan"), index=df.index)), errors="coerce")
    return total.div(available.where(available > 0)).mul(100)


def calculate_remaining_time(df: pd.DataFrame) -> pd.Series:
    available = pd.to_numeric(df.get("tiempo_disponible_min", pd.Series(float("nan"), index=df.index)), errors="coerce")
    return available - calculate_acquisition_time(df)
