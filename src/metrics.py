from __future__ import annotations

import numpy as np
import pandas as pd


def compute_acquisition_metrics(
    df: pd.DataFrame,
    col_desplazamiento: str = "tiempo_desplazamiento_min",
    col_fila: str = "tiempo_fila_min",
    col_entrega: str = "tiempo_entrega_min",
    col_disponible: str = "tiempo_disponible_min",
) -> pd.DataFrame:
    """Calcula tiempo total, IPT exploratorio (%) y tiempo restante (min).

    Reglas:
    - total = desplazamiento + fila + entrega
    - IPT = 100 * total / disponible
    - restante = disponible - total
    - Se conservan valores IPT > 100 % y restante < 0.
    - Si falta algún componente o disponible <= 0, devuelve NaN.
    """
    result = df.copy()

    desplazamiento = pd.to_numeric(result[col_desplazamiento], errors="coerce")
    fila = pd.to_numeric(result[col_fila], errors="coerce")
    entrega = pd.to_numeric(result[col_entrega], errors="coerce")
    disponible = pd.to_numeric(result[col_disponible], errors="coerce")

    # Si falta cualquiera de los 3 componentes, total es NaN
    componentes_validos = desplazamiento.notna() & fila.notna() & entrega.notna()
    total = np.where(componentes_validos, desplazamiento + fila + entrega, np.nan)

    # Si falta algún componente o disponible es 0 (o negativo), IPT y restante son NaN
    disponible_valido = disponible.notna() & (disponible > 0)
    calculo_valido = componentes_validos & disponible_valido

    ipt = np.where(calculo_valido, 100.0 * total / disponible, np.nan)
    restante = np.where(calculo_valido, disponible - total, np.nan)

    result["tiempo_total_min"] = total.astype(float)
    result["ipt_pct"] = ipt.astype(float)
    result["tiempo_restante_min"] = restante.astype(float)

    return result


def calculate_acquisition_time(df: pd.DataFrame) -> pd.Series:
    """Compatibilidad con el análisis de impacto: suma los tres componentes."""
    parts = ["tiempo_desplazamiento_min", "tiempo_fila_min", "tiempo_entrega_min"]
    if not set(parts) <= set(df.columns):
        return pd.Series(float("nan"), index=df.index)
    return df[parts].apply(pd.to_numeric, errors="coerce").sum(axis=1, min_count=3)


def calculate_time_pressure_index(df: pd.DataFrame) -> pd.Series:
    """Compatibilidad con el análisis de impacto: IPT exploratorio en porcentaje."""
    total = calculate_acquisition_time(df)
    available = pd.to_numeric(
        df.get("tiempo_disponible_min", pd.Series(float("nan"), index=df.index)),
        errors="coerce",
    )
    return total.div(available.where(available > 0)).mul(100)


def calculate_remaining_time(df: pd.DataFrame) -> pd.Series:
    """Compatibilidad con el análisis de impacto: tiempo disponible menos total."""
    available = pd.to_numeric(
        df.get("tiempo_disponible_min", pd.Series(float("nan"), index=df.index)),
        errors="coerce",
    )
    return available - calculate_acquisition_time(df)
