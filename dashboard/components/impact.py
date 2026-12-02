"""Impact, satisfaction and technology pages with compact layouts."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis.impact import (
    analyze_academic_impact,
    analyze_food_behavior,
    analyze_impact_cross_tabs,
    analyze_technology_acceptance,
)
from dashboard.components.ui import render_kpi_row, render_note


def _show_origin(df: pd.DataFrame) -> None:
    if "origen_datos" in df:
        origins = df["origen_datos"].dropna().astype(str).str.strip()
        if not origins.empty:
            st.caption("Origen declarado en el archivo: " + ", ".join(sorted(origins.unique())))


def _cross_tab(title: str, table: pd.DataFrame) -> None:
    with st.expander(title, expanded=False):
        if table.empty:
            st.info("No hay pares de respuestas válidas para esta comparación.")
            return
        st.caption("Porcentajes dentro de cada intervalo de tiempo (n = pares válidos). Asociaciones descriptivas; no implican causalidad.")
        st.dataframe(
            table.rename(
                columns={
                    "tiempo": "Tiempo",
                    "respuesta": "Respuesta",
                    "count": "Conteo",
                    "n": "n del grupo",
                    "percent": "Porcentaje del grupo",
                }
            ),
            hide_index=True,
            use_container_width=True,
        )


def render_food(df: pd.DataFrame) -> None:
    st.header("Impacto académico y alimentario")
    st.caption(f"Muestra activa: n={len(df)}. Las asociaciones son descriptivas y no prueban causalidad.")
    _show_origin(df)
    food = analyze_food_behavior(df)
    academic = analyze_academic_impact(df)
    render_kpi_row(
        [
            {"label": "Sustituyen por snacks", "value": f"{food['snacks']['percent']:.1f}%", "caption": f"n={food['snacks']['n']}"},
            {"label": "Omiten el almuerzo", "value": f"{food['omission']['percent']:.1f}%", "caption": f"n={food['omission']['n']}"},
            {"label": "Reportan retrasos", "value": f"{academic['delay']['percent']:.1f}%", "caption": f"n={academic['delay']['n']}"},
            {"label": "Alguna afectación académica", "value": f"{academic['any']['percent']:.1f}%", "caption": f"n={academic['any']['n']}"},
        ],
        columns=4,
    )
    food_tab, academic_tab, satisfaction_tab, relations_tab = st.tabs(
        ["Impacto alimentario", "Impacto académico", "Satisfacción", "Relaciones y comparaciones"]
    )
    with food_tab:
        table = pd.DataFrame(
            {
                "Indicador": ["Sustitución por snacks", "Omisión de almuerzo"],
                "Porcentaje": [food["snacks"]["percent"], food["omission"]["percent"]],
            }
        )
        figure = px.bar(table, x="Porcentaje", y="Indicador", orientation="h", text_auto=".1f", title="Decisiones alimentarias asociadas al tiempo")
        figure.update_xaxes(ticksuffix=" %")
        figure.update_layout(height=300, margin=dict(l=10, r=20, t=55, b=30))
        st.plotly_chart(figure, use_container_width=True)
        render_note("Una respuesta puede contribuir a una categoría favorable según la frecuencia declarada; los denominadores se muestran en las tarjetas.")
    with academic_tab:
        table = pd.DataFrame(
            {
                "Indicador": ["Retrasos a clases", "Inasistencias", "Alguna afectación"],
                "Porcentaje": [academic["delay"]["percent"], academic["absence"]["percent"], academic["any"]["percent"]],
            }
        )
        figure = px.bar(table, x="Porcentaje", y="Indicador", orientation="h", text_auto=".1f", title="Impacto académico reportado")
        figure.update_xaxes(ticksuffix=" %")
        figure.update_layout(height=330, margin=dict(l=10, r=20, t=55, b=30))
        st.plotly_chart(figure, use_container_width=True)
    with satisfaction_tab:
        satisfaction = food["satisfaction"]
        if satisfaction.empty:
            st.info("No hay respuestas válidas de satisfacción.")
        else:
            figure = px.bar(satisfaction, x="satisfaccion_actual", y="count", text="count", title="Satisfacción actual", labels={"satisfaccion_actual": "Puntuación (1–5)", "count": "Respuestas"})
            figure.update_layout(height=320, margin=dict(l=10, r=20, t=55, b=30))
            st.plotly_chart(figure, use_container_width=True)
            with st.expander("Ver tabla de satisfacción"):
                st.dataframe(satisfaction, hide_index=True, use_container_width=True)
    with relations_tab:
        cross = analyze_impact_cross_tabs(df)
        _cross_tab("Tiempo disponible y omisión del almuerzo", cross["available_by_omission"])
        _cross_tab("Tiempo disponible y decisión ante la fila", cross["available_by_queue_decision"])
        _cross_tab("Tiempo total de adquisición y retrasos", cross["total_by_delay"])


def render_technology(df: pd.DataFrame) -> None:
    st.header("Aceptación tecnológica declarada")
    st.caption(f"Muestra activa: n={len(df)}. Se mide disposición declarada, no adopción real.")
    _show_origin(df)
    result = analyze_technology_acceptance(df)
    render_kpi_row(
        [
            {"label": "Pedido anticipado favorable", "value": f"{result['advance_order']['percent']:.1f}%", "caption": f"n={result['advance_order']['n']}"},
            {"label": "Pago anticipado favorable", "value": f"{result['advance_payment']['percent']:.1f}%", "caption": f"n={result['advance_payment']['n']}"},
            {"label": "Conocen los menús", "value": f"{result['menu_awareness']['percent']:.1f}%", "caption": f"n={result['menu_awareness']['n']}"},
            {"label": "Consultan menús digitales", "value": f"{result['menu_consultation']['percent']:.1f}%", "caption": f"n={result['menu_consultation']['n']}"},
        ],
        columns=4,
    )
    services, orders, platforms, features = st.tabs(
        ["Servicios digitales actuales", "Pedidos y pagos", "Preferencia de plataforma", "Funcionalidades prioritarias"]
    )
    with services:
        table = pd.DataFrame(
            {
                "Indicador": ["Conocimiento de menús", "Consulta digital de menús"],
                "Porcentaje": [result["menu_awareness"]["percent"], result["menu_consultation"]["percent"]],
            }
        )
        figure = px.bar(table, x="Porcentaje", y="Indicador", orientation="h", text_auto=".1f", title="Uso declarado de información digital")
        figure.update_xaxes(ticksuffix=" %")
        figure.update_layout(height=280, margin=dict(l=10, r=20, t=55, b=30))
        st.plotly_chart(figure, use_container_width=True)
    with orders:
        table = pd.DataFrame(
            {
                "Indicador": ["Pedido anticipado", "Pago anticipado"],
                "Porcentaje": [result["advance_order"]["percent"], result["advance_payment"]["percent"]],
            }
        )
        figure = px.bar(table, x="Porcentaje", y="Indicador", orientation="h", text_auto=".1f", title="Disposición declarada")
        figure.update_xaxes(ticksuffix=" %")
        figure.update_layout(height=280, margin=dict(l=10, r=20, t=55, b=30))
        st.plotly_chart(figure, use_container_width=True)
    with platforms:
        table = result["platform"]
        if table.empty:
            st.info("No hay respuestas válidas de plataforma.")
        else:
            figure = px.bar(table.sort_values("count"), x="count", y="plataforma_preferida", orientation="h", text="count", title="Plataforma preferida", labels={"count": "Respuestas", "plataforma_preferida": "Plataforma"})
            figure.update_layout(height=max(300, 50 * len(table)), margin=dict(l=10, r=20, t=55, b=30))
            st.plotly_chart(figure, use_container_width=True)
    with features:
        table = result["features"]
        if table.empty:
            st.info("No hay funcionalidades válidas.")
        else:
            figure = px.bar(table.sort_values("count"), x="count", y="feature", orientation="h", text="count", title="Funcionalidades solicitadas", labels={"count": "Estudiantes", "feature": "Funcionalidad"})
            figure.update_layout(height=max(330, 50 * len(table)), margin=dict(l=10, r=20, t=55, b=30))
            st.plotly_chart(figure, use_container_width=True)
            st.caption("Las respuestas eran de selección múltiple; los conteos pueden sumar más que el número de estudiantes.")
