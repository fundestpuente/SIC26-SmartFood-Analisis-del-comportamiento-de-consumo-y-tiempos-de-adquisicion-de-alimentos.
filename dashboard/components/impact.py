import streamlit as st
from src.analysis.impact import analyze_academic_impact, analyze_food_behavior, analyze_technology_acceptance


def render_food(df):
    st.header("Impacto alimentario y académico")
    food = analyze_food_behavior(df)
    academic = analyze_academic_impact(df)
    for title, result in [("Sustitución por snacks", food["snacks"]), ("Omisión de almuerzo", food["omission"]),
                          ("Retrasos", academic["delay"]), ("Inasistencias", academic["absence"]),
                          ("Alguna afectación académica", academic["any"])]:
        st.metric(title, f"{result['percent']:.1f}%" if result["n"] else "Sin datos", f"n={result['n']}")
    if len(food["satisfaction"]):
        st.bar_chart(food["satisfaction"].set_index("satisfaccion_actual")["count"])


def render_technology(df):
    st.header("Aceptación tecnológica declarada")
    result = analyze_technology_acceptance(df)
    for title, key in [("Pedido anticipado", "advance_order"), ("Pago anticipado", "advance_payment"),
                       ("Conocimiento de menús", "menu_awareness"), ("Consulta digital de menús", "menu_consultation")]:
        item = result[key]
        st.metric(title, f"{item['percent']:.1f}%" if item["n"] else "Sin datos", f"n={item['n']}")
    for key, index, title in [("platform", "plataforma_preferida", "Plataforma preferida"),
                              ("features", "feature", "Funcionalidades solicitadas")]:
        st.subheader(title)
        if len(result[key]):
            st.bar_chart(result[key].set_index(index)["count"])
