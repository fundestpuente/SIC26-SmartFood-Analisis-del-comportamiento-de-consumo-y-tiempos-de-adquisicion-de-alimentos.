import pandas as pd
from src.analysis.impact import analyze_academic_impact, analyze_technology_acceptance, get_preferred_features


def test_no_double_count(sample):
    result = analyze_academic_impact(sample)
    assert result["any"] == {"n": 2, "count": 1, "percent": 50.0}


def test_technology_and_features(sample):
    sample["usaria_pedido_anticipado"] = ["Probablemente sí", pd.NA]
    sample["funcionalidades_preferidas"] = ["Menús; Retiro", "Menús"]
    assert analyze_technology_acceptance(sample)["advance_order"]["percent"] == 100
    assert get_preferred_features(sample).iloc[0]["count"] == 2
