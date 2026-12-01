import pandas as pd
import pytest
from src.data_loader import load_dataset
from src.preprocessing import preprocess_data, generate_quality_report


def test_missing_file():
    with pytest.raises(FileNotFoundError):
        load_dataset("missing.csv")


def test_schema_and_copy():
    with pytest.raises(ValueError):
        preprocess_data(pd.DataFrame({"facultad": ["FIEC"]}))
    raw = pd.DataFrame({"id_estudiante": ["A"], "facultad": ["fiec"], "retraso_clases": ["Sí"]})
    clean = preprocess_data(raw)
    assert clean.loc[0, "facultad"] == "FIEC"
    assert clean.loc[0, "retraso_clases"]
    assert raw.loc[0, "facultad"] == "fiec"


def test_quality_errors():
    raw = pd.DataFrame({"id_estudiante": ["A", "A"], "facultad": ["FIEC", "BAD"], "presupuesto_usd": [-1, 2]})
    assert len(generate_quality_report(preprocess_data(raw))["errors"]) == 3


def test_invalid_values_reported():
    raw = pd.DataFrame({"id_estudiante": ["A"], "facultad": ["FIEC"],
                        "presupuesto_usd": ["abc"], "hora_almuerzo": ["25:90"]})
    errors = generate_quality_report(raw)["errors"]
    assert "Número inválido: presupuesto_usd" in errors
    assert "Hora de almuerzo inválida" in errors
