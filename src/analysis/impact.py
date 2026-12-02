"""Descriptive food and academic impact, and stated technology interest."""
import pandas as pd

from src.analysis.consumption import distribution
from src.metrics import calculate_acquisition_time

FAVORABLE_ORDER = {"probablemente sí", "definitivamente sí"}
FAVORABLE_PAYMENT = {"sí"}
FREQUENCIES = {"nunca", "rara vez", "a veces", "frecuentemente", "siempre"}
ORDER_OPTIONS = {"definitivamente no", "probablemente no", "no estoy seguro",
                 "probablemente sí", "definitivamente sí"}
PAYMENT_OPTIONS = {"sí", "no", "tal vez"}
TIME_LABELS = ["0–15 min", ">15–30 min", ">30–60 min", ">60 min"]
TABLE_COLUMNS = ["tiempo", "respuesta", "count", "n", "percent"]


def _column(df, name):
    return df[name] if name in df else pd.Series(pd.NA, index=df.index, dtype="object")


def _normalized(values):
    return values.astype("string").str.strip().str.lower().replace("", pd.NA)


def _rate(values, favorable, allowed=None):
    valid = _normalized(values).dropna()
    if allowed is not None:
        valid = valid[valid.isin(allowed)]
    count = int(valid.isin(favorable).sum())
    return {"n": len(valid), "count": count,
            "percent": 100 * count / len(valid) if len(valid) else float("nan")}


def _boolean(values):
    """Accept processed nullable booleans and the documented raw yes/no forms."""
    normalized = _normalized(values)
    return normalized.map({"true": True, "false": False, "sí": True, "si": True,
                           "no": False, "1": True, "0": False, "yes": True}).astype("boolean")


def analyze_academic_impact(df):
    delay = _boolean(_column(df, "retraso_clases"))
    absence = _boolean(_column(df, "falta_clases"))
    affected = delay.fillna(False) | absence.fillna(False)
    # A "no" is conclusive only if both questions were answered.
    valid = affected | (delay.notna() & absence.notna())
    count = int(affected[valid].sum())
    n = int(valid.sum())
    return {"delay": _rate(delay, {"true"}, {"true", "false"}),
            "absence": _rate(absence, {"true"}, {"true", "false"}),
            "any": {"n": n, "count": count,
                    "percent": 100 * count / n if n else float("nan")}}


def calculate_academic_impact_rate(df):
    return analyze_academic_impact(df)["any"]["percent"]


def analyze_food_behavior(df):
    return {"snacks": _rate(_column(df, "frecuencia_sustitucion_snacks"),
                            {"a veces", "frecuentemente", "siempre"}, FREQUENCIES),
            "omission": _rate(_column(df, "frecuencia_omision_almuerzo"),
                              {"a veces", "frecuentemente", "siempre"}, FREQUENCIES),
            "satisfaction": distribution(df, "satisfaccion_actual")}


def get_preferred_features(df):
    values = _column(df, "funcionalidades_preferidas").dropna().astype(str)
    # Each student's answer contributes at most once per feature.
    labels = {}
    features = []
    for answer in values:
        seen = set()
        for part in answer.split(";"):
            feature = part.strip()
            key = feature.casefold()
            if key and key not in seen:
                labels.setdefault(key, feature)
                features.append(labels[key])
                seen.add(key)
    counts = pd.Series(features, dtype="string").value_counts()
    return counts.rename_axis("feature").reset_index(name="count")


def analyze_technology_acceptance(df):
    return {"advance_order": _rate(_column(df, "usaria_pedido_anticipado"),
                                    FAVORABLE_ORDER, ORDER_OPTIONS),
            "advance_payment": _rate(_column(df, "acepta_pago_anticipado"),
                                      FAVORABLE_PAYMENT, PAYMENT_OPTIONS),
            "menu_awareness": _rate(_boolean(_column(df, "conoce_menus_mi_espol")),
                                    {"true"}, {"true", "false"}),
            "menu_consultation": _rate(_boolean(_column(df, "consulta_menus_digitales")),
                                      {"true"}, {"true", "false"}),
            "platform": distribution(df, "plataforma_preferida"),
            "features": get_preferred_features(df)}


def _time_groups(values):
    numeric = pd.to_numeric(values, errors="coerce").where(lambda x: x >= 0)
    return pd.cut(numeric, bins=[-0.001, 15, 30, 60, float("inf")],
                  labels=TIME_LABELS)


def _cross_tab(times, responses, allowed=None):
    groups = _time_groups(times)
    answers = _normalized(responses)
    if allowed is not None:
        answers = answers.where(answers.isin(allowed))
    valid = pd.DataFrame({"tiempo": groups, "respuesta": answers}).dropna()
    if valid.empty:
        return pd.DataFrame(columns=TABLE_COLUMNS)
    categories = sorted(valid["respuesta"].unique())
    counts = valid.groupby(["tiempo", "respuesta"], observed=False).size()
    index = pd.MultiIndex.from_product([TIME_LABELS, categories],
                                       names=["tiempo", "respuesta"])
    table = counts.reindex(index, fill_value=0).rename("count").reset_index()
    table["n"] = table.groupby("tiempo")["count"].transform("sum")
    table["percent"] = 100 * table["count"] / table["n"].replace(0, float("nan"))
    return table[TABLE_COLUMNS]


def analyze_impact_cross_tabs(df):
    """Long tables: count and percent among valid pairs within each time band."""
    available = _column(df, "tiempo_disponible_min")
    total = calculate_acquisition_time(df)
    return {
        "available_by_omission": _cross_tab(
            available, _column(df, "frecuencia_omision_almuerzo"), FREQUENCIES),
        "available_by_queue_decision": _cross_tab(
            available, _column(df, "decision_ante_fila")),
        "total_by_delay": _cross_tab(
            total, _boolean(_column(df, "retraso_clases")), {"true", "false"}),
    }
