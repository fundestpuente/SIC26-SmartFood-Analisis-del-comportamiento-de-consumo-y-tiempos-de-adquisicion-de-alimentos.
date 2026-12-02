"""Compact, tabbed acquisition-time visualizations."""
from __future__ import annotations

from datetime import time

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analysis.acquisition import (
    METHODOLOGICAL_NOTES,
    classify_peak_lunch_window,
    summarize_acquisition_variables,
)
from src.metrics import calculate_acquisition_time, calculate_time_pressure_index, calculate_remaining_time
from dashboard.components.ui import (
    add_mean_median_lines,
    establishment_column,
    render_kpi_row,
    render_note,
    style_boxplot,
)


def should_render_heatmap(
    df: pd.DataFrame,
    row_col: str = "franja_almuerzo",
    col_col: str = "establecimiento_frecuente",
    min_records_per_cell: int = 3,
) -> tuple[bool, pd.DataFrame]:
    """Legacy guard used by tests for very small cross-tab cells."""
    if df.empty or row_col not in df.columns or col_col not in df.columns:
        return False, pd.DataFrame()
    valid = df.dropna(subset=[row_col, col_col])
    if valid.empty:
        return False, pd.DataFrame()
    counts = pd.crosstab(valid[row_col], valid[col_col])
    if counts.empty or (counts.values < min_records_per_cell).any():
        return False, counts
    return True, counts


def _boxplot(df: pd.DataFrame, x: str, y: str, title: str, x_label: str) -> go.Figure:
    figure = px.box(
        df,
        x=x,
        y=y,
        points="suspectedoutliers",
        labels={x: x_label, y: "Minutos"},
        title=title,
    )
    style_boxplot(figure)
    figure.update_yaxes(title_text="Minutos (min)")
    figure.update_layout(height=390, margin=dict(l=10, r=20, t=55, b=30))
    return figure


def _histogram(values: pd.Series, title: str, x_label: str) -> go.Figure:
    frame = values.to_frame("valor")
    figure = px.histogram(frame, x="valor", nbins=10, labels={"valor": x_label, "count": "Respuestas"}, title=title)
    add_mean_median_lines(figure, values)
    figure.update_xaxes(title_text=x_label, ticksuffix=" min")
    figure.update_yaxes(title_text="Respuestas")
    figure.update_layout(height=340, margin=dict(l=10, r=20, t=55, b=30))
    return figure


def _time_buckets(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series.astype("string"), format="%H:%M", errors="coerce")
    minutes = parsed.dt.hour * 60 + parsed.dt.minute
    bucket = (minutes // 30) * 30
    return bucket.map(
        lambda value: (
            pd.NA
            if pd.isna(value)
            else f"{int(value // 60):02d}:{int(value % 60):02d}"
        )
    ).astype("string")


def _heatmap_data(df: pd.DataFrame, establishment_col: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = {"hora_almuerzo", establishment_col, "tiempo_fila_min"}
    if not required <= set(df.columns):
        return pd.DataFrame(), pd.DataFrame()
    valid = df[list(required)].copy()
    valid["tiempo_fila_min"] = pd.to_numeric(valid["tiempo_fila_min"], errors="coerce")
    valid["horario"] = _time_buckets(valid["hora_almuerzo"])
    valid = valid.dropna(subset=["horario", establishment_col, "tiempo_fila_min"])
    if valid.empty:
        return pd.DataFrame(), pd.DataFrame()
    summary = (
        valid.groupby([establishment_col, "horario"], observed=True)["tiempo_fila_min"]
        .agg(mediana="median", n="size")
        .reset_index()
    )
    median = summary.pivot(index=establishment_col, columns="horario", values="mediana")
    counts = summary.pivot(index=establishment_col, columns="horario", values="n").fillna(0)
    return median, counts


def render_acquisition_dashboard(
    df: pd.DataFrame,
    col_hora: str = "hora_almuerzo",
    col_establecimiento: str = "establecimiento_frecuente",
    col_fila: str = "tiempo_fila_min",
    col_max_aceptable: str = "tiempo_maximo_aceptable_min",
    min_cell_heatmap: int = 3,
) -> None:
    st.subheader("Tiempos de adquisición")
    st.caption(f"Muestra activa: n={len(df)}. {METHODOLOGICAL_NOTES['alcance']}")
    if df.empty:
        st.info("No hay registros disponibles para visualizar los tiempos de adquisición.")
        return

    active_establishment = establishment_column(df)
    working = df.copy()
    if col_hora not in working.columns and "hora_adquisicion" in working.columns:
        col_hora = "hora_adquisicion"
    if col_establecimiento not in working.columns and "establecimiento" in working.columns:
        col_establecimiento = "establecimiento"
    if active_establishment in working.columns:
        col_establecimiento = active_establishment
    if col_max_aceptable not in working.columns and "espera_maxima_aceptable_min" in working.columns:
        col_max_aceptable = "espera_maxima_aceptable_min"

    total = calculate_acquisition_time(working)
    pressure = calculate_time_pressure_index(working)
    remaining = calculate_remaining_time(working)
    valid_pressure = pressure.dropna()
    summary = summarize_acquisition_variables(working).set_index("variable")
    render_kpi_row(
        [
            {"label": "Espera media", "value": f"{summary.loc['fila', 'media']:.1f} min" if summary.loc['fila', 'n'] else "Sin datos"},
            {"label": "Tiempo total medio", "value": f"{summary.loc['total', 'media']:.1f} min" if summary.loc['total', 'n'] else "Sin datos"},
            {"label": "Tiempo disponible medio", "value": f"{summary.loc['disponible', 'media']:.1f} min" if summary.loc['disponible', 'n'] else "Sin datos"},
            {"label": "IPT medio", "value": f"{valid_pressure.mean():.1f}%" if not valid_pressure.empty else "Sin datos"},
        ],
        columns=4,
    )
    st.caption("Caja: rango intercuartílico · línea: mediana · marcador: media · rojo: valores atípicos")

    distributions, establishments, profile, pressure_tab, heatmap = st.tabs(
        ["Distribución de tiempos", "Por establecimiento", "Perfil horario", "Presión de tiempo", "Cruce horario"]
    )
    with distributions:
        left, right = st.columns(2)
        with left:
            values = pd.to_numeric(working.get(col_fila), errors="coerce").dropna()
            if values.empty:
                st.info("No hay tiempos de espera válidos.")
            else:
                st.plotly_chart(_histogram(values, "Distribución del tiempo en fila", "Espera en fila (min)"), use_container_width=True)
        with right:
            values = total.dropna()
            if values.empty:
                st.info("No hay tiempos totales válidos.")
            else:
                st.plotly_chart(_histogram(values, "Distribución del tiempo total", "Tiempo total (min)"), use_container_width=True)
        render_note("La media y la mediana usan el mismo conjunto de respuestas válidas mostrado en cada gráfico.")
    with establishments:
        valid = working[[col_establecimiento, col_fila]].copy() if {col_establecimiento, col_fila} <= set(working.columns) else pd.DataFrame()
        if valid.empty:
            st.info("No hay datos suficientes para comparar establecimientos.")
        else:
            valid[col_fila] = pd.to_numeric(valid[col_fila], errors="coerce")
            valid = valid.dropna()
            valid["grupo_n"] = valid[col_establecimiento].map(
                valid[col_establecimiento].value_counts().map(lambda n: f"(n={n})")
            )
            valid["grupo_label"] = valid[col_establecimiento].astype(str) + " " + valid["grupo_n"]
            title = "Espera por establecimiento específico estimado" if active_establishment == "establecimiento_especifico_estimado" else "Espera por categoría declarada"
            st.plotly_chart(
                _boxplot(valid, "grupo_label", col_fila, title, "Establecimiento"),
                use_container_width=True,
            )
            st.caption("Los grupos pequeños deben interpretarse con cautela; el nombre del grupo incluye su n.")
    with profile:
        if col_hora not in working or col_fila not in working:
            st.info("Faltan columnas de horario o espera.")
        else:
            profile_df = working[[col_hora, col_fila]].copy()
            profile_df["franja"] = classify_peak_lunch_window(profile_df, col_hora=col_hora)
            profile_df[col_fila] = pd.to_numeric(profile_df[col_fila], errors="coerce")
            profile_df = profile_df.dropna(subset=["franja", col_fila])
            if profile_df.empty:
                st.info("No hay grupos horarios válidos.")
            else:
                figure = _boxplot(profile_df, "franja", col_fila, "Espera dentro y fuera de 11:30–14:00", "Franja")
                st.plotly_chart(figure, use_container_width=True)
                st.caption("H1 se trata como hipótesis exploratoria; la comparación no demuestra causalidad.")
    with pressure_tab:
        if valid_pressure.empty:
            st.info("No hay pares válidos de tiempo total y tiempo disponible.")
        else:
            figure = px.histogram(
                valid_pressure.to_frame("ipt"),
                x="ipt",
                nbins=10,
                labels={"ipt": "Índice de presión de tiempo (%)", "count": "Respuestas"},
                title="Índice de presión de tiempo",
            )
            add_mean_median_lines(figure, valid_pressure)
            figure.add_vline(x=100, line_color="#DC2626", line_dash="dash", annotation_text="100% disponible", annotation_position="top left")
            figure.update_xaxes(ticksuffix=" %")
            figure.update_layout(height=360, margin=dict(l=10, r=20, t=55, b=30))
            st.plotly_chart(figure, use_container_width=True)
            over = int((valid_pressure > 100).sum())
            render_note(f"{over} de {len(valid_pressure)} respuestas válidas superan el 100% del tiempo disponible.")
    with heatmap:
        median, counts = _heatmap_data(working, col_establecimiento)
        if median.empty:
            st.info("No hay suficientes columnas válidas para construir el cruce horario.")
        else:
            enough_cells = int((counts >= min_cell_heatmap).sum().sum())
            if enough_cells >= 4:
                figure = px.imshow(
                    median,
                    text_auto=".1f",
                    labels={"x": "Intervalo horario", "y": "Establecimiento", "color": "Mediana de espera (min)"},
                    title="Mediana de espera por intervalo horario y establecimiento",
                    color_continuous_scale="Greens",
                )
                st.plotly_chart(figure, use_container_width=True)
                st.caption(f"Solo se interpretan combinaciones con al menos {min_cell_heatmap} respuestas; el resto queda como ausencia de información.")
            else:
                frequency = counts.astype(int)
                figure = px.imshow(
                    frequency,
                    text_auto=True,
                    labels={"x": "Intervalo horario", "y": "Establecimiento", "color": "Respuestas"},
                    title="Frecuencia de respuestas por horario y establecimiento",
                    color_continuous_scale="Blues",
                )
                st.plotly_chart(figure, use_container_width=True)
                st.info("No hay suficientes celdas con 3 o más respuestas para mostrar medianas; se muestra la frecuencia observada.")


def render(df: pd.DataFrame) -> None:
    render_acquisition_dashboard(df)
