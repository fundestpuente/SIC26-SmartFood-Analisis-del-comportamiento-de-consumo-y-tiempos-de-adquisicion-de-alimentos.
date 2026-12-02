"""Impact and technology sections for the dashboard."""
import streamlit as st

from src.analysis.impact import (analyze_academic_impact, analyze_food_behavior,
                                 analyze_impact_cross_tabs, analyze_technology_acceptance)


def _show_origin(df):
    if "origen_datos" in df:
        origins = df["origen_datos"].dropna().astype(str).str.strip()
        if not origins.empty:
            st.caption("Origen declarado en el archivo: " + ", ".join(sorted(origins.unique())))


def _metric(title, result):
    st.metric(title, f"{result['percent']:.1f}%" if result["n"] else "Sin datos",
              f"{result['count']} de {result['n']}")


def _cross_tab(title, table):
    st.subheader(title)
    if table.empty:
        st.info("No hay pares de respuestas válidas para esta comparación.")
    else:
        st.caption("Porcentajes dentro de cada intervalo de tiempo (n = pares válidos). "
                   "Asociaciones descriptivas; no implican causalidad.")
        st.dataframe(table.rename(columns={"tiempo": "Tiempo", "respuesta": "Respuesta",
                                           "count": "Conteo", "n": "n del grupo",
                                           "percent": "Porcentaje del grupo"}),
                     hide_index=True)


def render_food(df):
    st.header("Impacto alimentario y académico")
    _show_origin(df)
    food = analyze_food_behavior(df)
    academic = analyze_academic_impact(df)
    for title, result in [("Sustitución por snacks", food["snacks"]),
                          ("Omisión de almuerzo", food["omission"]),
                          ("Retrasos", academic["delay"]),
                          ("Inasistencias", academic["absence"]),
                          ("Alguna afectación académica", academic["any"])]:
        _metric(title, result)
    st.caption("Snacks y omisión: A veces, Frecuentemente o Siempre. "
               "Alguna afectación: retraso o inasistencia, sin duplicar estudiantes.")
    if not food["satisfaction"].empty:
        st.subheader("Satisfacción actual")
        st.dataframe(food["satisfaction"], hide_index=True)
    cross = analyze_impact_cross_tabs(df)
    _cross_tab("Tiempo disponible y omisión del almuerzo", cross["available_by_omission"])
    _cross_tab("Tiempo disponible y decisión ante la fila", cross["available_by_queue_decision"])
    _cross_tab("Tiempo total de adquisición y retrasos", cross["total_by_delay"])


def render_technology(df):
    st.header("Aceptación tecnológica declarada")
    _show_origin(df)
    result = analyze_technology_acceptance(df)
    for title, key in [("Pedido anticipado", "advance_order"),
                       ("Pago anticipado", "advance_payment"),
                       ("Conocimiento de menús", "menu_awareness"),
                       ("Consulta digital de menús", "menu_consultation")]:
        _metric(title, result[key])
    st.caption("Pedido favorable: Probablemente sí o Definitivamente sí; pago favorable: Sí. "
               "Se mide disposición declarada, no adopción.")
    for key, title in [("platform", "Plataforma preferida"),
                       ("features", "Funcionalidades solicitadas")]:
        st.subheader(title)
        table = result[key]
        if table.empty:
            st.info("Sin respuestas válidas.")
        else:
            if key == "features":
                st.caption("Conteo de estudiantes por funcionalidad; una respuesta puede incluir varias.")
            st.dataframe(table, hide_index=True)
