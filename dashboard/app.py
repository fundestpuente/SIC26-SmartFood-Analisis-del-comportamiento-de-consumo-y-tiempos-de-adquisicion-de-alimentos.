"""Run with python -m streamlit run dashboard/app.py."""
import sys
import hashlib
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pandas as pd
import streamlit as st
from src.data_loader import load_dataset, DEFAULT_DATASET
from src.preprocessing import preprocess_data, generate_quality_report
from dashboard.components import overview, consumption, acquisition, impact

FILTER_KEYS = ("filter_facultad", "filter_establecimiento", "filter_horario", "filter_presupuesto", "filter_tiempo")


def load_and_validate(source=None):
    """Load a CSV path or uploaded file and reject inconsistent records."""
    raw = load_dataset(DEFAULT_DATASET if source is None else source) if source is None or isinstance(source, (str, Path)) else pd.read_csv(source, encoding="utf-8-sig")
    errors = generate_quality_report(raw)["errors"]
    if errors:
        raise ValueError("; ".join(errors))
    data = preprocess_data(raw)
    errors = generate_quality_report(data)["errors"]
    if errors:
        raise ValueError("; ".join(errors))
    return data


def clear_filters():
    """Remove widget values so Streamlit recreates each filter at its default."""
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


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
    st.caption("Análisis exploratorio de respuestas estudiantiles; el equipo confirmó como reales los datos del archivo predeterminado. Muestra no representativa.")
    uploaded = st.sidebar.file_uploader("Cargar CSV compatible", type="csv")
    source_id = hashlib.sha256(uploaded.getvalue()).hexdigest() if uploaded else "default"
    if st.session_state.get("source_id") != source_id:
        clear_filters()
        st.session_state["source_id"] = source_id
    try:
        df = load_and_validate(uploaded)
    except (ValueError, FileNotFoundError, pd.errors.ParserError, UnicodeError, pd.errors.EmptyDataError) as exc:
        st.error(f"No se pudo cargar el CSV: {exc}")
        return
    st.sidebar.caption(f"Registros disponibles: {len(df)}")
    if "origen_datos" in df:
        st.sidebar.caption("Procedencia: " + ", ".join(df["origen_datos"].dropna().unique().astype(str)))
    st.sidebar.button("Restablecer filtros", on_click=clear_filters)
    selections = {}
    for column, label, key in [("facultad", "Facultad", "filter_facultad"), ("establecimiento_frecuente", "Categoría de establecimiento", "filter_establecimiento"), ("hora_almuerzo", "Horario", "filter_horario")]:
        selections[column] = st.sidebar.multiselect(label, sorted(df[column].dropna().unique().tolist()), key=key) if column in df else []
    bounds = {}
    for column, label, key in [("presupuesto_usd", "Presupuesto, USD", "filter_presupuesto"), ("tiempo_disponible_min", "Tiempo disponible, min", "filter_tiempo")]:
        values = df[column].dropna() if column in df else pd.Series(dtype=float)
        bounds[column] = st.sidebar.slider(label, float(values.min()), float(values.max()), (float(values.min()), float(values.max())), key=key) if len(values) and values.min() < values.max() else None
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
