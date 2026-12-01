"""Validation and explicit, non-destructive type conversion."""
import re
import pandas as pd

FACULTIES = {"FIEC", "FIMCP", "FICT", "FCNM", "FCSH", "FADCOM", "FIMCM", "FCV"}
REQUIRED = {"id_estudiante", "facultad"}
NUMERIC = {"semestre", "dias_asistencia", "dias_compra_alimentos", "presupuesto_usd", "tiempo_disponible_min", "tiempo_desplazamiento_min", "tiempo_fila_min", "tiempo_entrega_min", "tiempo_maximo_aceptable_min", "satisfaccion_actual"}
BOOLEAN = {"retraso_clases", "falta_clases", "conoce_menus_mi_espol", "consulta_menus_digitales"}
TRUE = {"sí", "si", "true", "1", "yes"}
FALSE = {"no", "false", "0"}


def validate_schema(df: pd.DataFrame) -> list[str]:
    if df.empty:
        return ["El DataFrame está vacío"]
    return [f"Falta columna obligatoria: {name}" for name in sorted(REQUIRED - set(df.columns))]


def preprocess_data(df: pd.DataFrame) -> pd.DataFrame:
    result = df.copy(deep=True)
    result.columns = result.columns.str.strip().str.lower().str.replace(" ", "_")
    errors = validate_schema(result)
    if errors:
        raise ValueError("; ".join(errors))
    for column in result.select_dtypes(include=["object", "string"]).columns:
        result[column] = result[column].astype("string").str.strip().replace("", pd.NA)
    result["facultad"] = result["facultad"].str.upper()
    for column in NUMERIC & set(result.columns):
        result[column] = pd.to_numeric(result[column], errors="coerce")
    for column in BOOLEAN & set(result.columns):
        result[column] = result[column].map(_boolean).astype("boolean")
    return result


def _boolean(value):
    if pd.isna(value):
        return pd.NA
    word = str(value).strip().lower()
    return True if word in TRUE else False if word in FALSE else pd.NA


def generate_quality_report(df: pd.DataFrame) -> dict:
    errors = validate_schema(df)
    if errors:
        return {"rows": len(df), "missing": df.isna().sum().to_dict(), "errors": errors}
    if df["id_estudiante"].isna().any() or df["id_estudiante"].duplicated().any():
        errors.append("Identificadores vacíos o duplicados")
    invalid_faculty = df["facultad"].dropna().astype(str).str.upper().isin(FACULTIES)
    if not invalid_faculty.all():
        errors.append("Facultad no reconocida")
    for column in NUMERIC & set(df.columns):
        numbers = pd.to_numeric(df[column], errors="coerce")
        if (df[column].notna() & numbers.isna()).any():
            errors.append(f"Número inválido: {column}")
        if (numbers < 0).any():
            errors.append(f"Valores negativos: {column}")
        if column == "satisfaccion_actual" and (~numbers.dropna().between(1, 5)).any():
            errors.append("Satisfacción fuera de 1–5")
    if {"dias_asistencia", "dias_compra_alimentos"} <= set(df.columns):
        if (pd.to_numeric(df["dias_compra_alimentos"], errors="coerce") > pd.to_numeric(df["dias_asistencia"], errors="coerce")).any():
            errors.append("Días de compra superiores a asistencia")
    if "hora_almuerzo" in df:
        valid = df["hora_almuerzo"].dropna().astype(str).map(lambda x: bool(re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", x)))
        if not valid.all():
            errors.append("Hora de almuerzo inválida")
    for column in BOOLEAN & set(df.columns):
        values = df[column].dropna().astype(str).str.strip().str.lower()
        if not values.isin(TRUE | FALSE).all():
            errors.append(f"Booleano inválido: {column}")
    return {"rows": len(df), "missing": df.isna().sum().to_dict(), "errors": errors}
