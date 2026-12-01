import streamlit as st
from src.analysis.acquisition import analyze_acquisition
from src.metrics import calculate_acquisition_time, calculate_time_pressure_index, calculate_remaining_time


def render(df):
    st.header("Tiempos de adquisición")
    result = analyze_acquisition(df)
    for key, title in [("queue", "Espera en fila, min"), ("total", "Tiempo total, min"),
                       ("pressure", "Índice de presión de tiempo, %"), ("remaining", "Tiempo restante, min")]:
        if key in result["statistics"]:
            st.subheader(title)
            values = {"queue": df.get("tiempo_fila_min"), "total": calculate_acquisition_time(df),
                      "pressure": calculate_time_pressure_index(df), "remaining": calculate_remaining_time(df)}[key]
            st.caption(f"Respuestas válidas: {values.count()}")
            st.bar_chart(values.value_counts(bins=10).sort_index().rename_axis("intervalo")) if values.count() else st.info("Sin datos")
    for key, title in [("by_schedule", "Espera por horario"), ("by_establishment", "Espera por establecimiento")]:
        table = result[key]
        st.subheader(title)
        if len(table):
            st.dataframe(table, hide_index=True)
