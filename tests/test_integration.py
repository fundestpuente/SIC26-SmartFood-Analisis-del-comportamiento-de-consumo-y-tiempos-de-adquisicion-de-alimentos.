from io import BytesIO
from pathlib import Path
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from src.data_loader import load_dataset
from src.preprocessing import preprocess_data, generate_quality_report
from src.analysis.consumption import analyze_consumption
from src.analysis.acquisition import analyze_acquisition
from src.analysis.impact import analyze_academic_impact
from dashboard.app import filter_data, load_and_validate


def test_pipeline():
    data = preprocess_data(load_dataset())
    assert len(data) == 62
    assert not generate_quality_report(data)["errors"]
    assert analyze_consumption(data)["n"] == 62
    assert analyze_acquisition(data)["n"] == 62
    assert analyze_academic_impact(data)["any"]["n"] == 62
    assert filter_data(data, faculties=["FIEC"])["facultad"].eq("FIEC").all()
    assert filter_data(data, faculties=["X"]).empty


def test_loading_and_invalid_upload():
    assert len(load_and_validate()) == 62
    compatible = BytesIO(b"id_estudiante,facultad\nA,FIEC\n")
    assert len(load_and_validate(compatible)) == 1
    with pytest.raises(ValueError, match="Falta columna"):
        load_and_validate(BytesIO(b"facultad\nFIEC\n"))
    with pytest.raises(ValueError, match="El DataFrame"):
        load_and_validate(BytesIO(b"id_estudiante,facultad\n"))


def test_all_filters_and_empty_state():
    df = preprocess_data(load_dataset())
    chosen = df.iloc[0]
    result = filter_data(df, faculties=[chosen.facultad], establishments=[chosen.establecimiento_frecuente],
                         hours=[chosen.hora_almuerzo], budget=(chosen.presupuesto_usd, chosen.presupuesto_usd),
                         available=(chosen.tiempo_disponible_min, chosen.tiempo_disponible_min))
    assert len(result) >= 1
    assert result["facultad"].eq(chosen.facultad).all()
    assert filter_data(df, budget=(1000, 2000)).empty
    assert len(df) == 62


def test_estimated_establishment_distribution_is_available_without_replacing_categories():
    df = load_and_validate()
    assert "establecimiento_frecuente" in df.columns
    assert "establecimiento_especifico_estimado" in df.columns
    assert df["establecimiento_especifico_estimado"].nunique() == 8
    selected = filter_data(df, specific_establishments=["Comedor CELEX"])
    assert not selected.empty
    assert selected["establecimiento_especifico_estimado"].eq("Comedor CELEX").all()


def test_dashboard_navigation_and_reset():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "dashboard/app.py")).run(timeout=30)
    assert not app.exception
    assert len(app.metric) == 8
    app.sidebar.multiselect[0].set_value(["FIEC"]).run(timeout=30)
    assert not app.exception
    assert app.metric[0].value == "6"
    app.sidebar.button[0].click().run(timeout=30)
    assert not app.exception
    assert app.sidebar.multiselect[0].value == []
    assert app.metric[0].value == "62"
    for page in ("Consumo", "Adquisición", "Impacto", "Tecnología"):
        app.sidebar.radio[0].set_value(page).run(timeout=30)
        assert not app.exception, page


def test_dashboard_usability_sample_indicator_and_tooltips():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "dashboard/app.py")).run(timeout=30)
    assert not app.exception
    assert all(metric.help for metric in app.metric)
    assert any("n = 62" in caption.value for caption in app.caption)

    app.sidebar.multiselect[0].set_value(["FIEC"]).run(timeout=30)
    assert not app.exception
    assert any("n = 6" in caption.value and "62" in caption.value for caption in app.caption)

    app.sidebar.radio[0].set_value("Adquisición").run(timeout=30)
    assert not app.exception
    assert all(metric.help for metric in app.metric)
    assert any(metric.label == "IPT medio" and "Índice de Presión de Tiempo" in metric.help for metric in app.metric)
