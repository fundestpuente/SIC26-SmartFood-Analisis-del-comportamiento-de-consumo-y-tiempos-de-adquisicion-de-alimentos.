"""CSV input without dashboard dependencies."""
from pathlib import Path
import pandas as pd

DEFAULT_DATASET = Path(__file__).resolve().parents[1] / "data/raw/smartfood_datos_sinteticos.csv"


def load_dataset(path=DEFAULT_DATASET) -> pd.DataFrame:
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV no encontrado: {path}")
    try:
        data = pd.read_csv(path, encoding="utf-8-sig", dtype={"id_estudiante": "string"})
    except (UnicodeError, pd.errors.ParserError, ValueError) as exc:
        raise ValueError(f"CSV inválido: {exc}") from exc
    if data.empty or not len(data.columns):
        raise ValueError("El CSV está vacío")
    return data
