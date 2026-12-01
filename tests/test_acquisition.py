import pandas as pd
from src.metrics import calculate_acquisition_time, calculate_time_pressure_index, calculate_remaining_time


def test_time_indicators(sample):
    assert calculate_acquisition_time(sample).tolist() == [48, 15]
    assert calculate_time_pressure_index(sample).iloc[0] == 80
    assert pd.isna(calculate_time_pressure_index(sample).iloc[1])
    assert calculate_remaining_time(sample).tolist() == [12, -15]


def test_missing_component(sample):
    sample.loc[0, "tiempo_fila_min"] = pd.NA
    assert pd.isna(calculate_acquisition_time(sample).iloc[0])
