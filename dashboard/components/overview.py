import streamlit as st
import pandas as pd
from src.analysis.consumption import get_budget_statistics
from src.analysis.impact import analyze_academic_impact, analyze_technology_acceptance
from src.metrics import calculate_acquisition_time


def render(df):
    st.header("Resumen general")
    budget = get_budget_statistics(df)
    academic = analyze_academic_impact(df)["any"]
    order = analyze_technology_acceptance(df)["advance_order"]
    def average(column, suffix, decimals=1):
        values = pd.to_numeric(df[column], errors="coerce") if column in df else pd.Series(dtype=float)
        return (f"{values.mean():.{decimals}f}{suffix}" if values.count() else "Sin datos", values.count())

    total = calculate_acquisition_time(df)
    wait, wait_n = average("tiempo_fila_min", " min")
    satisfaction, satisfaction_n = average("satisfaccion_actual", "/5")
    metrics = [("Estudiantes", str(len(df)), len(df)), ("Facultades", str(df["facultad"].nunique()), len(df)),
               ("Presupuesto promedio", f"${budget['mean']:.2f}" if budget["n"] else "Sin datos", budget["n"]),
               ("Espera promedio", wait, wait_n),
               ("Adquisición promedio", f"{total.mean():.1f} min" if total.count() else "Sin datos", total.count()),
               ("Satisfacción promedio", satisfaction, satisfaction_n),
               ("Afectación académica", f"{academic['percent']:.1f}%" if academic["n"] else "Sin datos", academic["n"]),
               ("Pedido anticipado favorable", f"{order['percent']:.1f}%" if order["n"] else "Sin datos", order["n"])]
    for row in (metrics[:4], metrics[4:]):
        for col, (label, value, n) in zip(st.columns(4), row):
            col.metric(label, value)
            col.caption(f"n={n}")
