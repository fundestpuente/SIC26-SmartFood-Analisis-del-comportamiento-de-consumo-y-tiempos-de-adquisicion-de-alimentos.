"""Run with python -m streamlit run dashboard/app.py."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
from src.data_loader import load_dataset, DEFAULT_DATASET
from src.preprocessing import preprocess_data, generate_quality_report
from dashboard.components import overview, consumption, acquisition, impact


def filter_data(df, faculties=(), establishments=(), hours=(), budget=None, available=None):
    result = df.copy()
    for column, selected in [("facultad", faculties), ("establecimiento_frecuente", establishments), ("hora_almuerzo", hours)]:
        if selected and column in result:
            result = result[result[column].isin(selected)]
    for column, bounds in [("presupuesto_usd", budget), ("tiempo_disponible_min", available)]:
        if bounds is not None and column in result:
            result = result[result[column].between(*bounds)]
    return result


def main():
    st.set_page_config(page_title="SmartFood Analytics", page_icon="🥗", layout="wide")
    st.title("🥗 SmartFood Analytics")
    st.caption("Análisis exploratorio de 50 respuestas reales, según confirmación del equipo; muestra no representativa")
    uploaded = st.sidebar.file_uploader("Cargar CSV compatible", type="csv")
    try:
        raw = pd.read_csv(uploaded, encoding="utf-8-sig") if uploaded else load_dataset(DEFAULT_DATASET)
        source_report = generate_quality_report(raw)
        if source_report["errors"]:
            st.error("Problemas de calidad: " + "; ".join(source_report["errors"]))
            return
        df = preprocess_data(raw)
        report = generate_quality_report(df)
    except (ValueError, FileNotFoundError, pd.errors.ParserError, UnicodeError) as exc:
        st.error(f"No se pudo cargar el CSV: {exc}")
        return
    if report["errors"]:
        st.error("Problemas de calidad: " + "; ".join(report["errors"]))
        return
    st.sidebar.caption(f"Registros disponibles: {len(df)}")
    if "origen_datos" in df:
        st.sidebar.caption("Procedencia: " + ", ".join(df["origen_datos"].dropna().unique().astype(str)))
    if st.sidebar.button("Restablecer filtros"):
        st.rerun()
    selections = {}
    for column, label in [("facultad", "Facultad"), ("establecimiento_frecuente", "Establecimiento"), ("hora_almuerzo", "Horario")]:
        selections[column] = st.sidebar.multiselect(label, sorted(df[column].dropna().unique().tolist())) if column in df else []
    bounds = {}
    for column, label in [("presupuesto_usd", "Presupuesto, USD"), ("tiempo_disponible_min", "Tiempo disponible, min")]:
        values = df[column].dropna() if column in df else pd.Series(dtype=float)
        bounds[column] = st.sidebar.slider(label, float(values.min()), float(values.max()), (float(values.min()), float(values.max()))) if len(values) and values.min() < values.max() else None
    filtered = filter_data(df, selections["facultad"], selections["establecimiento_frecuente"], selections["hora_almuerzo"], bounds["presupuesto_usd"], bounds["tiempo_disponible_min"])
    st.caption(f"Registros tras filtros: {len(filtered)}")
    if filtered.empty:
        st.info("No hay registros con estos filtros. Restablece o amplía la selección.")
        return
    page = st.sidebar.radio("Sección", ["Resumen", "Consumo", "Adquisición", "Impacto", "Tecnología"])
    {"Resumen": overview.render, "Consumo": consumption.render, "Adquisición": acquisition.render,
     "Impacto": impact.render_food, "Tecnología": impact.render_technology}[page](filtered)


if __name__ == "__main__":
    main()
