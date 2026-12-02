"""Compact, tabbed consumption analysis for SmartFood."""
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
from dashboard.components.ui import (
    add_mean_median_lines,
    establishment_column,
    render_kpi_row,
    render_note,
    style_boxplot,
)


def _render_category_chart(
    table: pd.DataFrame,
    column: str,
    title: str,
    axis_label: str,
    horizontal: bool = True,
) -> None:
    if table.empty:
        st.info(f"No hay respuestas válidas para {title.lower()}.")
        return
    n = int(table["count"].sum())
    if horizontal:
        figure = px.bar(
            table.sort_values("percent"),
            x="percent",
            y=column,
            orientation="h",
            text="count",
            labels={"percent": "Porcentaje (%)", column: axis_label},
            title=f"{title} (n={n})",
        )
    else:
        figure = px.bar(
            table,
            x=column,
            y="percent",
            text="count",
            labels={"percent": "Porcentaje (%)", column: axis_label},
            title=f"{title} (n={n})",
        )
    figure.update_xaxes(ticksuffix=" %")
    figure.update_traces(marker_color="#16A34A", textposition="outside")
    figure.update_layout(height=max(300, 45 * len(table)), margin=dict(l=10, r=20, t=55, b=30))
    st.plotly_chart(figure, use_container_width=True)


def _faculty_distribution(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if not {"facultad", column} <= set(df.columns):
        return pd.DataFrame(columns=["facultad", column, "count", "n_facultad", "percent"])
    valid = df[["facultad", column]].dropna()
    table = valid.groupby(["facultad", column]).size().reset_index(name="count")
    table["n_facultad"] = table.groupby("facultad")["count"].transform("sum")
    table["percent"] = table["count"] / table["n_facultad"] * 100
    return table


def _render_budget(df: pd.DataFrame) -> None:
    stats = get_budget_statistics(df)
    if stats["n"] == 0:
        st.info("No hay respuestas válidas de presupuesto para mostrar.")
        return
    render_kpi_row(
        [
            {"label": "Respuestas válidas", "value": stats["n"]},
            {"label": "Media", "value": f"${stats['mean']:.2f}"},
            {"label": "Mediana", "value": f"${stats['median']:.2f}"},
            {"label": "Rango", "value": f"${stats['min']:.2f}–${stats['max']:.2f}"},
        ],
        columns=4,
    )
    values = pd.to_numeric(df["presupuesto_usd"], errors="coerce").dropna()
    left, right = st.columns(2)
    with left:
        figure = px.histogram(
            values.to_frame("presupuesto_usd"),
            x="presupuesto_usd",
            nbins=10,
            labels={"presupuesto_usd": "Presupuesto por comida (USD)", "count": "Respuestas"},
            title="Distribución del presupuesto",
        )
        add_mean_median_lines(figure, values)
        figure.update_xaxes(tickprefix="$", ticksuffix=" USD")
        figure.update_layout(height=330, margin=dict(l=10, r=20, t=55, b=30))
        st.plotly_chart(figure, use_container_width=True)
    with right:
        figure = px.box(
            values.to_frame("presupuesto_usd"),
            x="presupuesto_usd",
            points="suspectedoutliers",
            labels={"presupuesto_usd": "Presupuesto por comida (USD)"},
            title="Rango y valores atípicos",
        )
        style_boxplot(figure)
        figure.update_xaxes(tickprefix="$", ticksuffix=" USD")
        figure.update_layout(height=330, margin=dict(l=10, r=20, t=55, b=30))
        st.plotly_chart(figure, use_container_width=True)
        st.caption("Caja: rango intercuartílico · línea: mediana · marcador: media · rojo: atípicos")


def render_consumption_dashboard(df: pd.DataFrame) -> None:
    st.subheader("Comportamiento de consumo")
    st.caption(f"Muestra activa: n={len(df)}. Los porcentajes usan solo respuestas válidas.")
    budget = get_budget_statistics(df)
    category = get_establishment_preferences(df)
    active_establishment = establishment_column(df)
    active_distribution = distribution(df, active_establishment)
    days = (
        pd.to_numeric(df["dias_compra_alimentos"], errors="coerce").dropna()
        if "dias_compra_alimentos" in df
        else pd.Series(dtype=float)
    )
    render_kpi_row(
        [
            {"label": "Compra de alimentos, media semanal", "value": f"{days.mean():.1f} días" if not days.empty else "Sin datos", "caption": f"n válido={len(days)}" if len(days) != len(df) else None},
            {"label": "Presupuesto medio", "value": f"${budget['mean']:.2f}" if budget["n"] else "Sin datos"},
            {"label": "Presupuesto mediano", "value": f"${budget['median']:.2f}" if budget["n"] else "Sin datos"},
            {"label": "Categoría más frecuente", "value": str(category.iloc[0]["establecimiento_frecuente"]) if not category.empty else "Sin datos"},
        ],
        columns=4,
    )

    habits, places, budget_tab, decisions = st.tabs(
        ["Hábitos de consumo", "Establecimientos", "Presupuesto", "Decisiones"]
    )
    with habits:
        left, right = st.columns(2)
        with left:
            _render_category_chart(
                get_consumption_frequency(df).sort_values("dias_compra_alimentos"),
                "dias_compra_alimentos",
                "Frecuencia semanal de compra",
                "Días por semana",
            )
        with right:
            _render_category_chart(
                distribution(df, "hora_almuerzo").sort_values("hora_almuerzo"),
                "hora_almuerzo",
                "Horarios habituales de almuerzo",
                "Hora",
                horizontal=False,
            )
    with places:
        if active_establishment == "establecimiento_especifico_estimado":
            render_note("Estos lugares son una distribución estimada por facultad para aprendizaje; no son respuestas observadas.")
            _render_category_chart(
                active_distribution,
                active_establishment,
                "Distribución estimada por establecimiento",
                "Establecimiento específico",
            )
            faculty_table = _faculty_distribution(df, active_establishment)
        else:
            _render_category_chart(
                active_distribution,
                active_establishment,
                "Categorías de establecimiento declaradas",
                "Categoría de establecimiento",
            )
            faculty_table = get_establishment_by_faculty(df)
        if not faculty_table.empty:
            faculty_table = faculty_table.copy()
            faculty_table["facultad_n"] = faculty_table["facultad"] + " (n=" + faculty_table["n_facultad"].astype(str) + ")"
            figure = px.bar(
                faculty_table,
                x="percent",
                y="facultad_n",
                color=active_establishment,
                orientation="h",
                barmode="stack",
                labels={"percent": "Porcentaje dentro de la facultad (%)", "facultad_n": "Facultad"},
                title="Preferencias por facultad",
            )
            figure.update_xaxes(ticksuffix=" %")
            figure.update_layout(height=max(320, 55 * faculty_table["facultad"].nunique()), margin=dict(l=10, r=20, t=55, b=30))
            st.plotly_chart(figure, use_container_width=True)
    with budget_tab:
        _render_budget(df)
    with decisions:
        left, right = st.columns(2)
        with left:
            _render_category_chart(
                get_queue_decisions(df),
                "decision_ante_fila",
                "Decisiones ante filas largas",
                "Decisión",
            )
        with right:
            _render_category_chart(
                distribution(df, "metodo_pago"),
                "metodo_pago",
                "Métodos de pago",
                "Método de pago",
            )


def render(df: pd.DataFrame) -> None:
    render_consumption_dashboard(df)
