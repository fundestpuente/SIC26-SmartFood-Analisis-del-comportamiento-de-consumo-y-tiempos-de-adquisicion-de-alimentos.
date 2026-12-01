import streamlit as st
from src.analysis.consumption import get_budget_statistics
from src.analysis.impact import analyze_academic_impact, analyze_technology_acceptance
from src.metrics import calculate_acquisition_time


def render(df):
    st.header("Resumen general")
    budget = get_budget_statistics(df)
    academic = analyze_academic_impact(df)["any"]
    order = analyze_technology_acceptance(df)["advance_order"]
    metrics = [("Estudiantes", len(df)), ("Facultades", df["facultad"].nunique()),
               ("Presupuesto promedio", f"${budget['mean']:.2f}" if budget["n"] else "Sin datos"),
               ("Espera promedio", f"{df['tiempo_fila_min'].mean():.1f} min" if "tiempo_fila_min" in df else "Sin datos"),
               ("Adquisición promedio", f"{calculate_acquisition_time(df).mean():.1f} min"),
               ("Satisfacción promedio", f"{df['satisfaccion_actual'].mean():.1f}/5" if "satisfaccion_actual" in df else "Sin datos"),
               ("Afectación académica", f"{academic['percent']:.1f}% (n={academic['n']})"),
               ("Pedido anticipado favorable", f"{order['percent']:.1f}% (n={order['n']})")]
    for row in (metrics[:4], metrics[4:]):
        for col, (label, value) in zip(st.columns(4), row):
            col.metric(label, value)
