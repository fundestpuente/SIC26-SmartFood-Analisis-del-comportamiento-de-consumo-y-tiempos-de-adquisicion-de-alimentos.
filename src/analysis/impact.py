"""Reported food and academic impact, and stated technology interest."""
import pandas as pd
from src.analysis.consumption import distribution

FAVORABLE_ORDER = {"probablemente sí", "definitivamente sí"}
FAVORABLE_PAYMENT = {"sí"}


def _rate(values, favorable):
    valid = values.dropna().astype(str).str.strip().str.lower()
    return {"n": len(valid), "count": int(valid.isin(favorable).sum()),
            "percent": float(valid.isin(favorable).mean() * 100) if len(valid) else float("nan")}


def _column(df, name):
    return df[name] if name in df else pd.Series(dtype="object")


def analyze_academic_impact(df):
    delay = _column(df, "retraso_clases").astype("boolean")
    absence = _column(df, "falta_clases").astype("boolean")
    both = pd.DataFrame({"delay": delay, "absence": absence})
    valid = both.notna().any(axis=1)
    affected = both.fillna(False).any(axis=1)
    return {"delay": _rate(delay, {"true"}), "absence": _rate(absence, {"true"}),
            "any": {"n": int(valid.sum()), "count": int((affected & valid).sum()),
                    "percent": float(100 * affected[valid].mean()) if valid.any() else float("nan")}}


def calculate_academic_impact_rate(df):
    return analyze_academic_impact(df)["any"]["percent"]


def analyze_food_behavior(df):
    return {"snacks": _rate(_column(df, "frecuencia_sustitucion_snacks"), {"a veces", "frecuentemente", "siempre"}),
            "omission": _rate(_column(df, "frecuencia_omision_almuerzo"), {"a veces", "frecuentemente", "siempre"}),
            "satisfaction": distribution(df, "satisfaccion_actual")}


def get_preferred_features(df):
    values = _column(df, "funcionalidades_preferidas").dropna().astype(str).str.split(";").explode().str.strip()
    values = values[values.ne("")]
    return values.value_counts().rename_axis("feature").reset_index(name="count")


def analyze_technology_acceptance(df):
    return {"advance_order": _rate(_column(df, "usaria_pedido_anticipado"), FAVORABLE_ORDER),
            "advance_payment": _rate(_column(df, "acepta_pago_anticipado"), FAVORABLE_PAYMENT),
            "menu_awareness": _rate(_column(df, "conoce_menus_mi_espol"), {"true"}),
            "menu_consultation": _rate(_column(df, "consulta_menus_digitales"), {"true"}),
            "platform": distribution(df, "plataforma_preferida"), "features": get_preferred_features(df)}
