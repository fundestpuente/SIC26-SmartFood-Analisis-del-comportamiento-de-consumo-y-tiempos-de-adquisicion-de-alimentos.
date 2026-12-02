from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis.consumption import (
    distribution,
    get_budget_statistics,
    get_consumption_frequency,
    get_establishment_by_faculty,
    get_establishment_preferences,
    get_queue_decisions,
)


def _render_category_chart(table: pd.DataFrame, column: str, title: str, axis_label: str) -> None:
    """Barras de porcentaje por categoría, con n de respuestas válidas en el título."""
    if table.empty:
        st.warning(f"Datos insuficientes para mostrar: {title.lower()}.")
        return
    n = int(table["count"].sum())
    fig = px.bar(
        table,
        x=column,
        y="percent",
        text=table["count"].astype(str) + " (" + table["percent"].round(1).astype(str) + " %)",
        labels={column: axis_label, "percent": "Porcentaje de respuestas válidas (%)"},
        title=f"{title} (n={n})",
    )
    fig.update_yaxes(ticksuffix=" %")
    fig.update_traces(textposition="outside")
    st.plotly_chart(fig, use_container_width=True)


def _render_budget(df: pd.DataFrame) -> None:
    stats = get_budget_statistics(df)
    if stats["n"] == 0:
        st.warning("No hay respuestas válidas de presupuesto para mostrar.")
        return

    col_n, col_mean, col_median = st.columns(3)
    col_n.metric("Respuestas válidas (n)", stats["n"])
    col_mean.metric("Media (USD)", f"${stats['mean']:.2f}")
    col_median.metric("Mediana (USD)", f"${stats['median']:.2f}")

    values = pd.to_numeric(df["presupuesto_usd"], errors="coerce").dropna()
    fig = px.histogram(
        values.to_frame("presupuesto_usd"),
        x="presupuesto_usd",
        nbins=10,
        labels={"presupuesto_usd": "Presupuesto por comida (USD)", "count": "Estudiantes"},
        title=f"Distribución del presupuesto por comida (USD) (n={stats['n']})",
    )
    fig.update_xaxes(tickprefix="$")
    fig.update_yaxes(title_text="Número de estudiantes")
    st.plotly_chart(fig, use_container_width=True)


def _render_establishment_by_faculty(df: pd.DataFrame) -> None:
    table = get_establishment_by_faculty(df)
    if table.empty:
        st.warning("Datos insuficientes para comparar establecimientos por facultad.")
        return
    table = table.copy()
    table["facultad_n"] = table["facultad"] + " (n=" + table["n_facultad"].astype(str) + ")"
    fig = px.bar(
        table,
        x="facultad_n",
        y="percent",
        color="establecimiento_frecuente",
        barmode="group",
        labels={
            "facultad_n": "Facultad (tamaño de grupo)",
            "percent": "Porcentaje dentro de la facultad (%)",
            "establecimiento_frecuente": "Categoría de establecimiento",
        },
        title="Preferencia de categoría de establecimiento por facultad (%)",
    )
    fig.update_yaxes(ticksuffix=" %")
    st.plotly_chart(fig, use_container_width=True)
    st.caption(
        "Los grupos por facultad son pequeños; los porcentajes son exploratorios, "
        "no representativos de toda la facultad."
    )


def render_consumption_dashboard(df: pd.DataFrame) -> None:
    """Renderiza el análisis de hábitos de consumo en Streamlit."""
    st.subheader("Análisis de hábitos de consumo")
    st.caption(
        "Los porcentajes usan solo respuestas válidas. Los establecimientos son categorías "
        "genéricas de la encuesta, no locales verificables."
    )

    if df.empty:
        st.info("No hay registros disponibles para visualizar los hábitos de consumo.")
        return

    st.markdown("### 1. Presupuesto por comida")
    _render_budget(df)

    st.markdown("### 2. Categoría de establecimiento frecuente")
    _render_category_chart(
        get_establishment_preferences(df),
        "establecimiento_frecuente",
        "Categoría de establecimiento frecuente (%)",
        "Categoría de establecimiento",
    )

    st.markdown("### 3. Establecimiento por facultad")
    _render_establishment_by_faculty(df)

    st.markdown("### 4. Horario de almuerzo")
    _render_category_chart(
        distribution(df, "hora_almuerzo").sort_values("hora_almuerzo"),
        "hora_almuerzo",
        "Hora habitual de almuerzo (%)",
        "Hora de almuerzo",
    )

    st.markdown("### 5. Frecuencia de compra")
    _render_category_chart(
        get_consumption_frequency(df).sort_values("dias_compra_alimentos"),
        "dias_compra_alimentos",
        "Días por semana que compra alimentos (%)",
        "Días de compra por semana",
    )

    st.markdown("### 6. Método de pago")
    _render_category_chart(
        distribution(df, "metodo_pago"),
        "metodo_pago",
        "Método de pago (%)",
        "Método de pago",
    )

    st.markdown("### 7. Decisión ante filas largas")
    _render_category_chart(
        get_queue_decisions(df),
        "decision_ante_fila",
        "Decisión ante fila larga (%)",
        "Decisión",
    )


def render(df: pd.DataFrame) -> None:
    """Punto de entrada compatible con la aplicación principal."""
    render_consumption_dashboard(df)
