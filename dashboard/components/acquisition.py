from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analysis.acquisition import METHODOLOGICAL_NOTES, classify_peak_lunch_window


def should_render_heatmap(
    df: pd.DataFrame,
    row_col: str = "franja_almuerzo",
    col_col: str = "establecimiento_frecuente",
    min_records_per_cell: int = 3,
) -> tuple[bool, pd.DataFrame]:
    """Evalúa si hay suficientes registros por celda para mostrar un mapa de calor."""
    if df.empty or row_col not in df.columns or col_col not in df.columns:
        return False, pd.DataFrame()

    valid = df.dropna(subset=[row_col, col_col])
    if valid.empty:
        return False, pd.DataFrame()

    counts = pd.crosstab(valid[row_col], valid[col_col])
    if counts.empty or (counts.values < min_records_per_cell).any():
        return False, counts

    return True, counts


def render_acquisition_dashboard(
    df: pd.DataFrame,
    col_hora: str = "hora_almuerzo",
    col_establecimiento: str = "establecimiento_frecuente",
    col_fila: str = "tiempo_fila_min",
    col_max_aceptable: str = "tiempo_maximo_aceptable_min",
    min_cell_heatmap: int = 3,
) -> None:
    """Renderiza las comparaciones visuales de tiempos de adquisición en Streamlit."""
    st.subheader("Análisis de tiempos de adquisición y espera")
    st.caption(
        f"{METHODOLOGICAL_NOTES['alcance']} {METHODOLOGICAL_NOTES['hipotesis_exploratorias']}"
    )

    if df.empty:
        st.info("No hay registros disponibles para visualizar los tiempos de adquisición.")
        return

    working = df.copy()
    # Compatibilidad con CSV o fixtures que usen los nombres históricos.
    if col_hora not in working.columns and "hora_adquisicion" in working.columns:
        col_hora = "hora_adquisicion"
    if col_establecimiento not in working.columns and "establecimiento" in working.columns:
        col_establecimiento = "establecimiento"
    if col_max_aceptable not in working.columns and "espera_maxima_aceptable_min" in working.columns:
        col_max_aceptable = "espera_maxima_aceptable_min"
    working["franja_almuerzo"] = classify_peak_lunch_window(working, col_hora=col_hora)

    # 1. Comparación por franja horaria (11:30–14:00 vs. fuera)
    st.markdown("### 1. Espera en fila por franja horaria (11:30–14:00 vs. fuera)")
    horario_df = working.dropna(subset=["franja_almuerzo", col_fila]).copy()
    if not horario_df.empty:
        counts_h = horario_df["franja_almuerzo"].value_counts().to_dict()
        horario_df["grupo_n"] = horario_df["franja_almuerzo"].map(
            lambda g: f"{g} (n={counts_h.get(g, 0)})"
        )
        fig_horario = px.box(
            horario_df,
            x="grupo_n",
            y=col_fila,
            points="all",
            labels={
                "grupo_n": "Franja horaria (tamaño de grupo)",
                col_fila: "Tiempo de espera en fila (minutos)",
            },
            title="Distribución de espera en fila dentro y fuera de 11:30–14:00 (min)",
        )
        fig_horario.update_yaxes(title_text="Minutos (min)", ticksuffix=" min")
        st.plotly_chart(fig_horario, use_container_width=True)
    else:
        st.warning("Datos insuficientes para comparar por franja horaria.")

    # 2. Comparación por establecimiento
    st.markdown("### 2. Espera en fila por establecimiento")
    est_df = working.dropna(subset=[col_establecimiento, col_fila]).copy()
    if not est_df.empty:
        counts_e = est_df[col_establecimiento].value_counts().to_dict()
        est_df["est_n"] = est_df[col_establecimiento].map(
            lambda e: f"{e} (n={counts_e.get(e, 0)})"
        )
        fig_est = px.box(
            est_df,
            x="est_n",
            y=col_fila,
            points="all",
            labels={
                "est_n": "Establecimiento (tamaño de grupo)",
                col_fila: "Tiempo de espera en fila (minutos)",
            },
            title="Comparación de espera en fila por establecimiento (min)",
        )
        fig_est.update_yaxes(title_text="Minutos (min)", ticksuffix=" min")
        st.plotly_chart(fig_est, use_container_width=True)
    else:
        st.warning("Datos insuficientes para comparar por establecimiento.")

    # 3. Comparación entre espera habitual y espera máxima aceptable
    st.markdown("### 3. Espera habitual en fila vs. espera máxima aceptable")
    comp_df = working.dropna(subset=[col_fila, col_max_aceptable]).copy()
    if not comp_df.empty:
        summary_bars = pd.DataFrame(
            {
                "Indicador": [
                    "Espera habitual en fila",
                    "Espera máxima aceptable",
                ],
                "Mediana (min)": [
                    float(comp_df[col_fila].median()),
                    float(comp_df[col_max_aceptable].median()),
                ],
                "Media (min)": [
                    float(comp_df[col_fila].mean()),
                    float(comp_df[col_max_aceptable].mean()),
                ],
            }
        )
        fig_tol = go.Figure(
            data=[
                go.Bar(
                    name="Mediana (min)",
                    x=summary_bars["Indicador"],
                    y=summary_bars["Mediana (min)"],
                    text=summary_bars["Mediana (min)"].round(1).astype(str) + " min",
                    textposition="auto",
                ),
                go.Bar(
                    name="Media (min)",
                    x=summary_bars["Indicador"],
                    y=summary_bars["Media (min)"],
                    text=summary_bars["Media (min)"].round(1).astype(str) + " min",
                    textposition="auto",
                ),
            ]
        )
        fig_tol.update_layout(
            barmode="group",
            title=f"Espera habitual vs. máxima aceptable (n={len(comp_df)})",
            xaxis_title="Métrica de espera",
            yaxis_title="Minutos (min)",
        )
        fig_tol.update_yaxes(ticksuffix=" min")
        st.plotly_chart(fig_tol, use_container_width=True)
    else:
        st.warning("No hay pares válidos de espera habitual y máxima aceptable.")

    # 4. Mapa de calor condicional (se omite si hay pocos registros por celda)
    st.markdown("### 4. Cruce horario × establecimiento")
    render_hm, cell_counts = should_render_heatmap(
        working,
        row_col="franja_almuerzo",
        col_col=col_establecimiento,
        min_records_per_cell=min_cell_heatmap,
    )
    if not render_hm:
        st.info(
            f"Mapa de calor omitido: existen celdas con menos de {min_cell_heatmap} registros "
            "en el cruce horario × establecimiento, por lo que una agregación visual sería poco representativa."
        )
    else:
        pivot_median = working.pivot_table(
            index="franja_almuerzo",
            columns=col_establecimiento,
            values=col_fila,
            aggfunc="median",
        )
        fig_hm = px.imshow(
            pivot_median,
            text_auto=".1f",
            labels={
                "x": "Establecimiento",
                "y": "Franja horaria",
                "color": "Mediana de fila (min)",
            },
            title="Mediana de espera en fila por horario y establecimiento (min)",
        )
        st.plotly_chart(fig_hm, use_container_width=True)


def render(df: pd.DataFrame) -> None:
    """Punto de entrada compatible con la aplicación principal."""
    render_acquisition_dashboard(df)
