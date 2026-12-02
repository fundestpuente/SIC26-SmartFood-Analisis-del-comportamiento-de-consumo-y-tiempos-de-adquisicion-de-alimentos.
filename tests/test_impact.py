import math

import pandas as pd
from src.analysis.impact import (analyze_academic_impact, analyze_food_behavior,
                                 analyze_impact_cross_tabs, analyze_technology_acceptance,
                                 get_preferred_features)


def test_no_double_count(sample):
    result = analyze_academic_impact(sample)
    assert result["any"] == {"n": 2, "count": 1, "percent": 50.0}


def test_technology_and_features(sample):
    sample["usaria_pedido_anticipado"] = ["Probablemente sí", pd.NA]
    sample["funcionalidades_preferidas"] = ["Menús; Retiro", "Menús"]
    assert analyze_technology_acceptance(sample)["advance_order"]["percent"] == 100
    assert get_preferred_features(sample).iloc[0]["count"] == 2


def test_valid_denominators_and_partial_academic_answers():
    df = pd.DataFrame({
        "retraso_clases": [True, False, False, pd.NA, pd.NA],
        "falta_clases": [True, False, pd.NA, True, pd.NA],
        "frecuencia_sustitucion_snacks": ["A veces", "Nunca", "", pd.NA, "Desconocido"],
        "frecuencia_omision_almuerzo": ["Rara vez", "Frecuentemente", "Siempre", None, ""],
    })
    impact = analyze_academic_impact(df)
    assert impact["delay"] == {"n": 3, "count": 1, "percent": 100 / 3}
    assert impact["absence"] == {"n": 3, "count": 2, "percent": 200 / 3}
    assert impact["any"] == {"n": 3, "count": 2, "percent": 200 / 3}
    food = analyze_food_behavior(df)
    assert food["snacks"] == {"n": 2, "count": 1, "percent": 50.0}
    assert food["omission"] == {"n": 3, "count": 2, "percent": 200 / 3}


def test_technology_missing_categories_and_repeated_features():
    df = pd.DataFrame({
        "usaria_pedido_anticipado": ["Probablemente sí", "Definitivamente sí",
                                     "Probablemente no", "", "Invalido"],
        "acepta_pago_anticipado": ["Sí", "Tal vez", "No", pd.NA, "Invalido"],
        "conoce_menus_mi_espol": [True, False, pd.NA, pd.NA, pd.NA],
        "consulta_menus_digitales": [False, pd.NA, pd.NA, pd.NA, pd.NA],
        "plataforma_preferida": ["App", pd.NA, "Web", "", pd.NA],
        "funcionalidades_preferidas": ["Menús; menús; Retiro", "Menús;Retiro;Retiro",
                                      "  ; ", pd.NA, "Pago"],
    })
    result = analyze_technology_acceptance(df)
    assert result["advance_order"] == {"n": 3, "count": 2, "percent": 200 / 3}
    assert result["advance_payment"] == {"n": 3, "count": 1, "percent": 100 / 3}
    assert result["menu_awareness"] == {"n": 2, "count": 1, "percent": 50.0}
    assert result["menu_consultation"] == {"n": 1, "count": 0, "percent": 0.0}
    assert dict(zip(result["features"]["feature"], result["features"]["count"])) == {
        "Menús": 2, "Retiro": 2, "Pago": 1}


def test_cross_tabs_use_valid_pairs_and_include_empty_time_bands():
    df = pd.DataFrame({
        "tiempo_disponible_min": [10, 10, 25, 45, None, 90],
        "frecuencia_omision_almuerzo": ["Nunca", "A veces", "Nunca", pd.NA, "A veces", "Nunca"],
        "decision_ante_fila": ["Esperar", "Esperar", "Cambiar", pd.NA, "Esperar", "Cambiar"],
        "tiempo_desplazamiento_min": [5, 5, 5, 5, 5, pd.NA],
        "tiempo_fila_min": [5, 5, 15, 35, 35, 5],
        "tiempo_entrega_min": [5, 5, 5, 5, 5, 5],
        "retraso_clases": [True, False, True, pd.NA, True, True],
    })
    cross = analyze_impact_cross_tabs(df)
    omission = cross["available_by_omission"]
    first = omission[(omission["tiempo"] == "0–15 min") & (omission["respuesta"] == "a veces")].iloc[0]
    assert (first["count"], first["n"], first["percent"]) == (1, 2, 50)
    empty = omission[omission["tiempo"] == ">30–60 min"]
    assert (empty["n"] == 0).all()
    assert empty["percent"].isna().all()
    assert cross["available_by_queue_decision"].query("tiempo == '0–15 min'")["n"].eq(2).all()
    delays = cross["total_by_delay"]
    assert delays.query("tiempo == '0–15 min' and respuesta == 'true'")["count"].iloc[0] == 1
    assert delays.query("tiempo == '>30–60 min'")["n"].eq(1).all()
    assert delays.query("tiempo == '>30–60 min' and respuesta == 'true'")["count"].iloc[0] == 1


def test_empty_optional_columns_and_no_valid_answers(sample):
    result = analyze_impact_cross_tabs(sample[["id_estudiante"]])
    assert all(table.empty for table in result.values())
    assert get_preferred_features(sample[["id_estudiante"]]).empty
    academic = analyze_academic_impact(sample[["id_estudiante"]])
    assert academic["any"]["n"] == 0
    assert math.isnan(academic["any"]["percent"])
    assert analyze_technology_acceptance(sample[["id_estudiante"]])["advance_order"]["n"] == 0


def test_dashboard_impact_renders_tables_and_missing_data(monkeypatch, sample):
    from dashboard.components import impact

    sample["frecuencia_omision_almuerzo"] = ["Nunca", pd.NA]
    sample["decision_ante_fila"] = ["Esperar", "Cambiar"]
    calls = {"tables": [], "info": []}
    for name in ("header", "subheader", "caption", "metric"):
        monkeypatch.setattr(impact.st, name, lambda *args, **kwargs: None)
    monkeypatch.setattr(impact.st, "dataframe",
                        lambda table, **kwargs: calls["tables"].append(table))
    monkeypatch.setattr(impact.st, "info",
                        lambda message: calls["info"].append(message))

    impact.render_food(sample)
    impact.render_technology(sample)
    assert calls["info"]
    assert len(calls["tables"]) == 3


def test_default_dataset_is_synthetic_and_matches_validated_aggregates():
    from src.data_loader import load_dataset
    from src.preprocessing import preprocess_data, generate_quality_report

    df = preprocess_data(load_dataset())
    assert len(df) == 50
    assert set(df["origen_datos"].dropna()) == {"Sintético"}
    assert generate_quality_report(df)["errors"] == []
    assert analyze_food_behavior(df)["snacks"]["count"] == 26
    assert analyze_food_behavior(df)["omission"]["count"] == 12
    assert analyze_academic_impact(df)["any"]["count"] == 13
    assert analyze_technology_acceptance(df)["advance_order"]["count"] == 16
    assert analyze_technology_acceptance(df)["advance_payment"]["count"] == 14
