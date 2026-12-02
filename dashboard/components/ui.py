"""Reusable visual helpers for the SmartFood Streamlit dashboard."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st


def inject_styles() -> None:
    """Apply the shared visual language once per Streamlit run."""
    st.markdown(
        """
        <style>
        [data-testid="stMetric"] {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 0.8rem;
            padding: 0.85rem 1rem;
            min-height: 6.2rem;
        }
        [data-testid="stMetricLabel"] { color: #475569; font-weight: 600; }
        [data-testid="stMetricValue"] { color: #166534; font-size: 1.75rem; }
        [data-testid="stMetricDelta"] { font-size: 0.8rem; }
        div[data-testid="stExpander"] { border: 1px solid #E2E8F0; border-radius: 0.7rem; }
        .smartfood-note {
            background: #F0FDF4;
            border-left: 4px solid #16A34A;
            border-radius: 0.4rem;
            padding: 0.7rem 0.9rem;
            color: #14532D;
            margin: 0.4rem 0 1rem;
        }
        .smartfood-interpretation {
            background: #F8FAFC;
            border: 1px solid #CBD5E1;
            border-left: 4px solid #16A34A;
            border-radius: 0.65rem;
            padding: 0.85rem 1rem;
            color: #334155;
            line-height: 1.45;
            margin: 0.65rem 0 1rem;
        }
        .smartfood-interpretation strong { color: #14532D; }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_row(
    metrics: Sequence[Mapping[str, object]],
    columns: int = 4,
) -> None:
    """Render KPI cards in responsive rows while preserving native st.metric."""
    if not metrics:
        return
    columns = max(1, min(int(columns), 4))
    for start in range(0, len(metrics), columns):
        row = metrics[start : start + columns]
        cols = st.columns(columns)
        for col, item in zip(cols, row):
            with col:
                col.metric(
                    str(item.get("label", "")),
                    str(item.get("value", "Sin datos")),
                    help=item.get("help"),
                )
                caption = item.get("caption")
                if caption:
                    col.caption(str(caption))


def render_note(message: str) -> None:
    """Show a compact, consistent explanatory note."""
    st.markdown(f'<div class="smartfood-note">{message}</div>', unsafe_allow_html=True)


def render_interpretation(
    what: str,
    meaning: str,
    implication: str,
    considerations: str | None = None,
) -> None:
    """Render a dynamic, four-part interpretation panel below a chart."""
    parts = [
        f"<strong>¿Qué nos muestran los datos?</strong><br>{escape(what)}",
        f"<strong>Interpretación</strong><br>{escape(meaning)}",
        f"<strong>Implicación para SmartFood</strong><br>{escape(implication)}",
    ]
    if considerations:
        parts.append(f"<strong>Consideraciones estadísticas</strong><br>{escape(considerations)}")
    st.markdown(
        '<div class="smartfood-interpretation">' + "<br><br>".join(parts) + "</div>",
        unsafe_allow_html=True,
    )


def numeric_values(values: object) -> pd.Series:
    """Convert a vector to numeric values without changing the source frame."""
    return pd.to_numeric(values, errors="coerce").dropna()


def add_mean_median_lines(
    figure: go.Figure,
    values: object,
    axis: str = "x",
) -> go.Figure:
    """Add clearly labelled mean and median guides to a numeric chart."""
    clean = numeric_values(values)
    if clean.empty:
        return figure
    mean = float(clean.mean())
    median = float(clean.median())
    for value, label, color, dash in [
        (mean, f"Media {mean:.1f}", "#EA580C", "dash"),
        (median, f"Mediana {median:.1f}", "#1D4ED8", "dot"),
    ]:
        if axis == "y":
            figure.add_hline(
                y=value,
                line_color=color,
                line_dash=dash,
                annotation_text=label,
                annotation_position="top left",
            )
        else:
            figure.add_vline(
                x=value,
                line_color=color,
                line_dash=dash,
                annotation_text=label,
                annotation_position="top right",
            )
    return figure


def style_boxplot(figure: go.Figure) -> go.Figure:
    """Use consistent box, mean and outlier styling."""
    figure.update_traces(
        boxmean=True,
        marker=dict(color="#16A34A", outliercolor="#B91C1C", size=6),
        line=dict(color="#166534"),
        selector=dict(type="box"),
    )
    figure.update_layout(showlegend=False)
    return figure


def establishment_column(df: pd.DataFrame) -> str:
    """Select the active establishment field without mixing inferred and observed data."""
    if (
        df.attrs.get("establishment_mode") == "estimated"
        and "establecimiento_especifico_estimado" in df.columns
    ):
        return "establecimiento_especifico_estimado"
    return "establecimiento_frecuente"
