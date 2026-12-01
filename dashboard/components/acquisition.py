import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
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
            values = pd.to_numeric(values, errors="coerce").dropna()
            st.caption(f"Respuestas válidas: {len(values)}")
            if len(values):
                figure, axis = plt.subplots(figsize=(7, 3))
                axis.hist(values, bins=min(10, max(1, values.nunique())), color="#16A34A", edgecolor="white")
                axis.set_xlabel(title)
                axis.set_ylabel("Estudiantes")
                figure.tight_layout()
                st.pyplot(figure)
                plt.close(figure)
            else:
                st.info("Sin datos para este indicador.")
    for key, title in [("by_schedule", "Espera por horario"), ("by_establishment", "Espera por establecimiento")]:
        table = result[key]
        st.subheader(title)
        if len(table):
            st.bar_chart(table.set_index(table.columns[0])["mean"], color="#16A34A")
            st.dataframe(table, hide_index=True)
        else:
            st.info("No hay respuestas para esta comparación.")
