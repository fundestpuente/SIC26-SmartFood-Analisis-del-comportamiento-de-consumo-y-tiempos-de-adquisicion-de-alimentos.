import pandas as pd
import pytest


@pytest.fixture
def sample():
    return pd.DataFrame({
        "id_estudiante": ["A", "B"], "facultad": ["FIEC", "FCNM"],
        "tiempo_desplazamiento_min": [5, 2], "tiempo_fila_min": [35, 10],
        "tiempo_entrega_min": [8, 3], "tiempo_disponible_min": [60, 0],
        "presupuesto_usd": [3.0, 5.0], "retraso_clases": [True, False],
        "falta_clases": [True, False], "establecimiento_frecuente": ["Cafetería", "Comedor"],
    })
