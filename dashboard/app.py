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
from dashboard.components.ui import inject_styles

ESTIMATED_ESTABLISHMENTS = Path(__file__).resolve().parents[1] / "data/derived/smartfood_establecimientos_estimados.csv"
FILTER_KEYS = (
    "filter_facultad",
    "filter_establecimiento",
    "filter_establishment_specific",
    "filter_horario",
    "filter_presupuesto",
    "filter_tiempo",
    "use_estimated_establishments",
)


@st.cache_data(show_spinner=False)
def load_estimated_establishments() -> pd.DataFrame:
    """Load the optional derived distribution once per Streamlit session."""
    if not ESTIMATED_ESTABLISHMENTS.is_file():
        return pd.DataFrame(columns=["id_estudiante", "establecimiento_especifico_estimado"])
    table = pd.read_csv(ESTIMATED_ESTABLISHMENTS, encoding="utf-8-sig")
    return table[["id_estudiante", "establecimiento_especifico_estimado"]]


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
    if source is None and "id_estudiante" in data:
        estimated = load_estimated_establishments()
        data = data.merge(estimated, on="id_estudiante", how="left", validate="one_to_one")
    return data


def clear_filters():
    """Remove widget values so Streamlit recreates each filter at its default."""
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def filter_data(
    df,
    faculties=(),
    establishments=(),
    hours=(),
    budget=None,
    available=None,
    specific_establishments=(),
):
    result = df.copy()
    for column, selected in [("facultad", faculties), ("establecimiento_frecuente", establishments), ("hora_almuerzo", hours)]:
        if selected and column in result:
            result = result[result[column].isin(selected)]
    if specific_establishments and "establecimiento_especifico_estimado" in result:
        result = result[result["establecimiento_especifico_estimado"].isin(specific_establishments)]
    for column, bounds in [("presupuesto_usd", budget), ("tiempo_disponible_min", available)]:
        if bounds is not None and column in result:
            result = result[result[column].between(*bounds)]
    return result


def main():
    st.set_page_config(page_title="SmartFood Analytics", page_icon="🥗", layout="wide")
    inject_styles()
    st.title("🥗 SmartFood Analytics")
    st.caption("Análisis exploratorio de respuestas estudiantiles. La muestra es pequeña y no representa a toda ESPOL.")
    with st.sidebar:
        st.markdown("## Controles")
        with st.expander("Fuente de datos", expanded=True):
            uploaded = st.file_uploader("Cargar CSV compatible", type="csv")
            st.caption("El archivo predeterminado contiene datos reales declarados por el equipo.")
    source_id = hashlib.sha256(uploaded.getvalue()).hexdigest() if uploaded else "default"
    if st.session_state.get("source_id") != source_id:
        clear_filters()
        st.session_state["source_id"] = source_id
    try:
        df = load_and_validate(uploaded)
    except (ValueError, FileNotFoundError, pd.errors.ParserError, UnicodeError, pd.errors.EmptyDataError) as exc:
        st.error(f"No se pudo cargar el CSV: {exc}")
        return
    with st.sidebar:
        st.caption(f"Registros disponibles: {len(df)}")
        if "origen_datos" in df:
            st.caption("Procedencia: " + ", ".join(df["origen_datos"].dropna().unique().astype(str)))
        st.button("Restablecer filtros", on_click=clear_filters, type="secondary")
        with st.expander("Filtros de la encuesta", expanded=True):
            selections = {}
            for column, label, key in [
                ("facultad", "Facultad", "filter_facultad"),
                ("establecimiento_frecuente", "Categoría de establecimiento", "filter_establecimiento"),
                ("hora_almuerzo", "Horario", "filter_horario"),
            ]:
                selections[column] = (
                    st.multiselect(label, sorted(df[column].dropna().unique().tolist()), key=key)
                    if column in df
                    else []
                )
            use_estimated = bool(
                "establecimiento_especifico_estimado" in df
                and st.checkbox(
                    "Mostrar locales específicos estimados",
                    value=False,
                    key="use_estimated_establishments",
                    help="Distribución aproximada por facultad; no es una respuesta observada.",
                )
            )
            specific = (
                st.multiselect(
                    "Establecimiento específico (estimado)",
                    sorted(df["establecimiento_especifico_estimado"].dropna().unique().tolist()),
                    key="filter_establishment_specific",
                    disabled=not use_estimated,
                )
                if "establecimiento_especifico_estimado" in df
                else []
            )
            bounds = {}
            for column, label, key in [
                ("presupuesto_usd", "Presupuesto, USD", "filter_presupuesto"),
                ("tiempo_disponible_min", "Tiempo disponible, min", "filter_tiempo"),
            ]:
                values = df[column].dropna() if column in df else pd.Series(dtype=float)
                bounds[column] = (
                    st.slider(
                        label,
                        float(values.min()),
                        float(values.max()),
                        (float(values.min()), float(values.max())),
                        key=key,
                    )
                    if len(values) and values.min() < values.max()
                    else None
                )
        with st.expander("Navegación", expanded=True):
            page = st.radio("Sección", ["Resumen", "Consumo", "Adquisición", "Impacto", "Tecnología"])
    filtered = filter_data(
        df,
        selections["facultad"],
        selections["establecimiento_frecuente"],
        selections["hora_almuerzo"],
        bounds["presupuesto_usd"],
        bounds["tiempo_disponible_min"],
        specific if use_estimated else (),
    )
    filtered.attrs["establishment_mode"] = "estimated" if use_estimated else "category"
    status_col, export_col = st.columns([3, 1])
    with status_col:
        total_rows = len(df)
        shown_rows = len(filtered)
        pct_shown = (shown_rows / total_rows * 100) if total_rows else 0.0
        if shown_rows == total_rows:
            st.caption(f"Muestra activa: **n = {shown_rows}** de {total_rows} registros (sin filtros aplicados)")
        else:
            st.caption(f"Muestra filtrada: **n = {shown_rows}** de {total_rows} registros ({pct_shown:.1f} %)")
    if not filtered.empty:
        with export_col:
            st.download_button(
                "Descargar CSV filtrado",
                data=filtered.to_csv(index=False).encode("utf-8-sig"),
                file_name="smartfood_datos_filtrados.csv",
                mime="text/csv",
                help="Exporta en CSV (UTF-8) exactamente los registros visibles tras los filtros actuales.",
            )
    if filtered.empty:
        st.info("No hay registros con estos filtros. Restablece o amplía la selección.")
        return
    {"Resumen": overview.render, "Consumo": consumption.render, "Adquisición": acquisition.render,
     "Impacto": impact.render_food, "Tecnología": impact.render_technology}[page](filtered)


if __name__ == "__main__":
    main()
