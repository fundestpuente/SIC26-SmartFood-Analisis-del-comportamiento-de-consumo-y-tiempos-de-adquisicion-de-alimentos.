import numpy as np
import pandas as pd
import pytest

from dashboard.components.acquisition import should_render_heatmap
from src.analysis.acquisition import (
    compare_queue_by_group,
    run_acquisition_analysis,
    summarize_variable,
)
from src.metrics import (
    calculate_acquisition_time,
    calculate_remaining_time,
    calculate_time_pressure_index,
    compute_acquisition_metrics,
)
from src.data_loader import load_dataset
from src.preprocessing import preprocess_data


def test_manual_example_48_min_and_80_pct_ipt():
    """Verifica el ejemplo manual: 5 + 35 + 8 = 48 min, disponible = 60 -> IPT = 80 %, restante = 12."""
    df = pd.DataFrame(
        {
            "tiempo_desplazamiento_min": [5.0],
            "tiempo_fila_min": [35.0],
            "tiempo_entrega_min": [8.0],
            "tiempo_disponible_min": [60.0],
        }
    )
    out = compute_acquisition_metrics(df)

    assert out.loc[0, "tiempo_total_min"] == pytest.approx(48.0)
    assert out.loc[0, "ipt_pct"] == pytest.approx(80.0)
    assert out.loc[0, "tiempo_restante_min"] == pytest.approx(12.0)


def test_ipt_over_100_and_negative_remaining_preserved():
    """Verifica que IPT > 100 % y tiempo restante negativo no se recorten."""
    df = pd.DataFrame(
        {
            "tiempo_desplazamiento_min": [15.0],
            "tiempo_fila_min": [35.0],
            "tiempo_entrega_min": [10.0],
            "tiempo_disponible_min": [40.0],
        }
    )
    out = compute_acquisition_metrics(df)

    assert out.loc[0, "tiempo_total_min"] == pytest.approx(60.0)
    assert out.loc[0, "ipt_pct"] == pytest.approx(150.0)
    assert out.loc[0, "tiempo_restante_min"] == pytest.approx(-20.0)


def test_missing_components_and_zero_available_return_nan():
    """Verifica NaN cuando falta un componente o cuando tiempo_disponible es 0."""
    df = pd.DataFrame(
        {
            "tiempo_desplazamiento_min": [5.0, np.nan, 10.0],
            "tiempo_fila_min": [20.0, 15.0, 10.0],
            "tiempo_entrega_min": [5.0, 5.0, np.nan],
            "tiempo_disponible_min": [0.0, 45.0, 30.0],
        }
    )
    out = compute_acquisition_metrics(df)

    # Fila 0: disponible == 0 -> total=30, pero IPT y restante son NaN
    assert out.loc[0, "tiempo_total_min"] == pytest.approx(30.0)
    assert np.isnan(out.loc[0, "ipt_pct"])
    assert np.isnan(out.loc[0, "tiempo_restante_min"])

    # Fila 1 y 2: componentes ausentes -> total, IPT y restante son NaN
    for idx in (1, 2):
        assert np.isnan(out.loc[idx, "tiempo_total_min"])
        assert np.isnan(out.loc[idx, "ipt_pct"])
        assert np.isnan(out.loc[idx, "tiempo_restante_min"])


def test_percentiles_and_outliers_flagged_without_removal():
    """Verifica percentiles y detección de atípicos sin eliminar registros."""
    serie = pd.Series([5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 95.0])
    stats = summarize_variable(serie, "fila")

    # No se elimina el atípico (95.0): n sigue siendo 9
    assert stats["n"] == 9
    assert stats["mediana"] == pytest.approx(9.0)
    assert stats["p25"] == pytest.approx(7.0)
    assert stats["p75"] == pytest.approx(11.0)
    assert stats["n_atipicos"] == 1
    assert 95.0 in stats["valores_atipicos"]


def test_empty_groups_and_small_cells_omit_heatmap():
    """Verifica manejo seguro de grupos vacíos y omisión de heatmap con celdas pequeñas."""
    empty_df = pd.DataFrame(columns=["hora_adquisicion", "establecimiento", "tiempo_fila_min"])
    grouped_empty = compare_queue_by_group(empty_df, group_col="establecimiento")
    assert grouped_empty.empty
    assert "n" in grouped_empty.columns

    # Solo 2 registros en una celda (< 3) -> debe omitirse el heatmap
    small_df = pd.DataFrame(
        {
            "hora_adquisicion": ["12:00", "12:15", "09:00"],
            "establecimiento": ["Comedor A", "Comedor A", "Cafetería B"],
            "tiempo_fila_min": [20.0, 25.0, 5.0],
        }
    )
    analysis = run_acquisition_analysis(small_df)
    assert analysis["comparacion_horario"]["n"].sum() == 3
    assert "no implican causalidad" in analysis["notas_metodologicas"]["alcance"]

    render_hm, _ = should_render_heatmap(
        small_df.assign(franja_almuerzo=["Dentro de 11:30-14:00", "Dentro de 11:30-14:00", "Fuera de 11:30-14:00"]),
        min_records_per_cell=3,
    )
    assert render_hm is False


def test_legacy_time_indicators_remain_available(sample):
    assert calculate_acquisition_time(sample).tolist() == [48, 15]
    assert calculate_time_pressure_index(sample).iloc[0] == 80
    assert pd.isna(calculate_time_pressure_index(sample).iloc[1])
    assert calculate_remaining_time(sample).tolist() == [12, -15]


def test_legacy_time_indicator_requires_all_components(sample):
    sample.loc[0, "tiempo_fila_min"] = pd.NA
    assert pd.isna(calculate_acquisition_time(sample).iloc[0])


def test_default_survey_columns_produce_acquisition_results():
    df = preprocess_data(load_dataset())
    analysis = run_acquisition_analysis(df)
    summary = analysis["resumen_variables"].set_index("variable")

    assert summary.loc["total", "n"] == 62
    assert summary.loc["espera_maxima_aceptable", "n"] == 62
    assert analysis["comparacion_horario"]["n"].sum() == 62
    assert analysis["comparacion_establecimiento"]["n"].sum() == 62
