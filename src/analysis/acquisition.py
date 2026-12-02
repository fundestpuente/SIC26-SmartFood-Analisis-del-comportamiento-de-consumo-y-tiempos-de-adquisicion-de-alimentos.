from __future__ import annotations

from datetime import time
from typing import Any

import numpy as np
import pandas as pd

from src.metrics import (
    calculate_acquisition_time,
    calculate_remaining_time,
    calculate_time_pressure_index,
)

TARGET_VARIABLES: dict[str, str | None] = {
    "desplazamiento": "tiempo_desplazamiento_min",
    "fila": "tiempo_fila_min",
    "entrega": "tiempo_entrega_min",
    # Se deriva de desplazamiento + fila + entrega; no es una columna fuente.
    "total": None,
    "disponible": "tiempo_disponible_min",
    "espera_maxima_aceptable": "tiempo_maximo_aceptable_min",
}

METHODOLOGICAL_NOTES: dict[str, str] = {
    "alcance": (
        "Análisis descriptivo y comparativo de corte transversal. "
        "Las diferencias observadas entre horarios y establecimientos no implican causalidad."
    ),
    "hipotesis_exploratorias": (
        "H1 y H5 se tratan estrictamente como hipótesis exploratorias; "
        "no se afirman como confirmadas con estos datos."
    ),
}


def detect_outliers_iqr(series: pd.Series) -> dict[str, Any]:
    """Identifica valores atípicos mediante 1.5 * IQR sin eliminarlos."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    if clean.empty:
        return {
            "q1": np.nan,
            "q3": np.nan,
            "iqr": np.nan,
            "lower_bound": np.nan,
            "upper_bound": np.nan,
            "outlier_count": 0,
            "outlier_pct": 0.0,
            "outlier_indices": [],
            "outlier_values": [],
        }

    q1 = float(clean.quantile(0.25))
    q3 = float(clean.quantile(0.75))
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr

    mask = (clean < lower_bound) | (clean > upper_bound)
    outliers = clean[mask]

    return {
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "lower_bound": float(lower_bound),
        "upper_bound": float(upper_bound),
        "outlier_count": int(outliers.count()),
        "outlier_pct": float(100.0 * outliers.count() / len(clean)),
        "outlier_indices": outliers.index.tolist(),
        "outlier_values": [float(v) for v in outliers.tolist()],
    }


def summarize_variable(series: pd.Series, variable_name: str) -> dict[str, Any]:
    """Calcula n, media, mediana, desviación, percentiles y marca atípicos sin borrarlos."""
    clean = pd.to_numeric(series, errors="coerce").dropna()
    n = int(clean.count())

    if n == 0:
        return {
            "variable": variable_name,
            "n": 0,
            "media": np.nan,
            "mediana": np.nan,
            "desviacion": np.nan,
            "iqr": np.nan,
            "p10": np.nan,
            "p25": np.nan,
            "p50": np.nan,
            "p75": np.nan,
            "p90": np.nan,
            "p95": np.nan,
            "n_atipicos": 0,
            "valores_atipicos": [],
        }

    outlier_info = detect_outliers_iqr(clean)

    return {
        "variable": variable_name,
        "n": n,
        "media": float(clean.mean()),
        "mediana": float(clean.median()),
        "desviacion": float(clean.std(ddof=1)) if n > 1 else 0.0,
        "iqr": outlier_info["iqr"],
        "p10": float(clean.quantile(0.10)),
        "p25": float(clean.quantile(0.25)),
        "p50": float(clean.quantile(0.50)),
        "p75": float(clean.quantile(0.75)),
        "p90": float(clean.quantile(0.90)),
        "p95": float(clean.quantile(0.95)),
        "n_atipicos": outlier_info["outlier_count"],
        "valores_atipicos": outlier_info["outlier_values"],
    }


def summarize_acquisition_variables(
    df: pd.DataFrame,
    variable_map: dict[str, str | None] | None = None,
) -> pd.DataFrame:
    """Genera la tabla resumen para las 6 variables de tiempos sin alterar df."""
    mapping = variable_map or TARGET_VARIABLES
    rows = []
    for label, col in mapping.items():
        if col is not None and col in df.columns:
            rows.append(summarize_variable(df[col], label))
        elif label == "total":
            rows.append(summarize_variable(calculate_acquisition_time(df), label))
        else:
            rows.append(summarize_variable(pd.Series(dtype=float), label))
    return pd.DataFrame(rows)


def classify_peak_lunch_window(
    df: pd.DataFrame,
    col_hora: str = "hora_almuerzo",
    start_peak: time = time(11, 30),
    end_peak: time = time(14, 0),
) -> pd.Series:
    """Clasifica cada registro en 'Dentro de 11:30-14:00' o 'Fuera de 11:30-14:00'."""
    if df.empty or col_hora not in df.columns:
        return pd.Series(dtype="object", index=df.index)

    # Si la columna ya trae etiquetas categóricas de franja horaria
    raw = df[col_hora]
    if raw.dtype == "object" and raw.dropna().astype(str).str.contains("11:30", regex=False).any():
        return raw.apply(
            lambda x: (
                np.nan
                if pd.isna(x)
                else ("Dentro de 11:30-14:00" if "11:30" in str(x) else "Fuera de 11:30-14:00")
            )
        )

    parsed_times = pd.to_datetime(raw, format="%H:%M", errors="coerce")
    if parsed_times.isna().all():
        parsed_times = pd.to_datetime(raw, errors="coerce")

    def _label(ts: pd.Timestamp) -> float | str:
        if pd.isna(ts):
            return np.nan
        t = ts.time()
        if start_peak <= t <= end_peak:
            return "Dentro de 11:30-14:00"
        return "Fuera de 11:30-14:00"

    return parsed_times.apply(_label)


def compare_queue_by_group(
    df: pd.DataFrame,
    group_col: str,
    col_fila: str = "tiempo_fila_min",
    min_group_warning: int = 5,
) -> pd.DataFrame:
    """Compara la espera en fila por grupo reportando n, media, mediana, std y percentiles."""
    columns = [
        group_col,
        "n",
        "grupo_pequeno",
        "media",
        "mediana",
        "desviacion",
        "p25",
        "p75",
        "p90",
        "n_atipicos",
    ]
    if df.empty or group_col not in df.columns or col_fila not in df.columns:
        return pd.DataFrame(columns=columns)

    valid = df[[group_col, col_fila]].copy()
    valid[col_fila] = pd.to_numeric(valid[col_fila], errors="coerce")
    valid = valid.dropna(subset=[group_col, col_fila])

    if valid.empty:
        return pd.DataFrame(columns=columns)

    rows = []
    for group_val, subset in valid.groupby(group_col, observed=True):
        stats = summarize_variable(subset[col_fila], str(group_val))
        rows.append(
            {
                group_col: group_val,
                "n": stats["n"],
                "grupo_pequeno": stats["n"] < min_group_warning,
                "media": stats["media"],
                "mediana": stats["mediana"],
                "desviacion": stats["desviacion"],
                "p25": stats["p25"],
                "p75": stats["p75"],
                "p90": stats["p90"],
                "n_atipicos": stats["n_atipicos"],
            }
        )

    return pd.DataFrame(rows, columns=columns)


def run_acquisition_analysis(
    df: pd.DataFrame,
    col_hora: str = "hora_almuerzo",
    col_establecimiento: str = "establecimiento_frecuente",
    col_fila: str = "tiempo_fila_min",
) -> dict[str, Any]:
    """Orquesta el análisis exploratorio completo de tiempos de adquisición."""
    working = df.copy()
    # Compatibilidad con los nombres usados en los primeros fixtures del proyecto.
    if col_hora not in working.columns and "hora_adquisicion" in working.columns:
        col_hora = "hora_adquisicion"
    if col_establecimiento not in working.columns and "establecimiento" in working.columns:
        col_establecimiento = "establecimiento"
    working["franja_almuerzo"] = classify_peak_lunch_window(working, col_hora=col_hora)

    resumen_variables = summarize_acquisition_variables(working)
    comparacion_horario = compare_queue_by_group(
        working, group_col="franja_almuerzo", col_fila=col_fila
    )
    comparacion_establecimiento = compare_queue_by_group(
        working, group_col=col_establecimiento, col_fila=col_fila
    )

    return {
        "resumen_variables": resumen_variables,
        "comparacion_horario": comparacion_horario,
        "comparacion_establecimiento": comparacion_establecimiento,
        "notas_metodologicas": METHODOLOGICAL_NOTES,
    }


def analyze_acquisition(df: pd.DataFrame) -> dict[str, Any]:
    """Compatibilidad con la API inicial usada por el dashboard y sus pruebas."""
    series = {
        "total": calculate_acquisition_time(df),
        "pressure": calculate_time_pressure_index(df),
        "remaining": calculate_remaining_time(df),
    }
    if "tiempo_fila_min" in df.columns:
        series["queue"] = pd.to_numeric(df["tiempo_fila_min"], errors="coerce")

    statistics = {
        name: values.dropna().describe(percentiles=[0.25, 0.5, 0.75, 0.9]).to_dict()
        for name, values in series.items()
    }
    hour_col = "hora_almuerzo" if "hora_almuerzo" in df.columns else "hora_adquisicion"
    establishment_col = (
        "establecimiento_frecuente"
        if "establecimiento_frecuente" in df.columns
        else "establecimiento"
    )
    by_schedule = compare_queue_by_group(df, hour_col).rename(
        columns={"media": "mean", "mediana": "median"}
    )
    by_establishment = compare_queue_by_group(df, establishment_col).rename(
        columns={"media": "mean", "mediana": "median"}
    )
    return {
        "n": len(df),
        "statistics": statistics,
        "by_schedule": by_schedule,
        "by_establishment": by_establishment,
    }
