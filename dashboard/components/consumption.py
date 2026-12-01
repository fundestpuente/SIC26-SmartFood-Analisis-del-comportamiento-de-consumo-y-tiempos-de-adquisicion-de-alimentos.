import streamlit as st
from src.analysis.consumption import analyze_consumption


def render(df):
    st.header("Comportamiento de consumo")
    result = analyze_consumption(df)
    for name, title in [("establecimiento_frecuente", "Establecimientos habituales"), ("facultad", "Facultades"),
                        ("hora_almuerzo", "Horario de almuerzo"), ("metodo_pago", "Métodos de pago"),
                        ("decision_ante_fila", "Decisiones ante filas"), ("dias_compra_alimentos", "Compras por semana")]:
        table = result["distributions"][name]
        st.subheader(title)
        st.caption(f"Respuestas válidas: {int(table['count'].sum()) if len(table) else 0}")
        if len(table):
            st.bar_chart(table.set_index(name)["count"])
        else:
            st.info("No hay respuestas para esta variable.")
    if "presupuesto_usd" in df:
        st.subheader("Presupuesto, USD")
        st.bar_chart(df["presupuesto_usd"].value_counts().sort_index())
