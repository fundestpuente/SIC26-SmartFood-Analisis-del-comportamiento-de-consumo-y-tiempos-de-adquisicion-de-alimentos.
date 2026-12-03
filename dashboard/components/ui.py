"""Reusable visual helpers for the SmartFood Streamlit dashboard."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from dashboard.styles.theme import LIGHT_COLORS, Theme, get_theme, style_plotly


def _css_variables(values: dict[str, str]) -> str:
    return "\n".join(f"--sf-{key.replace('_', '-')}: {value};" for key, value in values.items())


def inject_styles(theme: Theme | None = None) -> None:
    """Apply the shared SmartFood design system to native Streamlit components."""
    active = theme or get_theme()
    st.markdown(
        f"""
        <style>
        :root {{
            {_css_variables(LIGHT_COLORS)}
            color-scheme: light;
        }}
        .stApp {{ background: var(--sf-background); color: var(--sf-text-primary); }}
        [data-testid="stHeader"] {{ background: var(--sf-background); }}
        section[data-testid="stSidebar"], [data-testid="stSidebar"], [data-testid="stSidebarContent"] {{ background: var(--sf-sidebar-background) !important; }}
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h1,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h2,
        section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] h3 {{ color: var(--sf-sidebar-text) !important; }}
        section[data-testid="stSidebar"] label,
        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"],
        section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
        section[data-testid="stSidebar"] [role="radiogroup"] label {{ color: var(--sf-sidebar-text-secondary) !important; }}
        section[data-testid="stSidebar"] [data-baseweb="select"] > div,
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] textarea {{ background: var(--sf-sidebar-surface) !important; color: var(--sf-sidebar-text) !important; border-color: var(--sf-border-strong) !important; }}
        section[data-testid="stSidebar"] [data-baseweb="select"] *,
        section[data-testid="stSidebar"] [data-baseweb="popover"] *,
        section[data-testid="stSidebar"] [role="option"] {{ color: var(--sf-sidebar-text) !important; }}
        section[data-testid="stSidebar"] button {{ color: var(--sf-sidebar-text) !important; border-color: var(--sf-border-strong) !important; }}
        section[data-testid="stSidebar"] button[kind="primary"] {{ background: var(--sf-sidebar-active) !important; }}
        section[data-testid="stSidebar"] hr {{ border-color: var(--sf-sidebar-text-secondary) !important; opacity: .35; }}
        [data-testid="stMetric"] {{
            background: var(--sf-surface);
            border: 1px solid var(--sf-border);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            min-height: 6.2rem;
            box-shadow: 0 1px 2px color-mix(in srgb, var(--sf-brand-deep-navy) 8%, transparent);
        }}
        [data-testid="stMetricLabel"] {{ color: var(--sf-text-secondary); font-weight: 600; font-size: 0.82rem; }}
        [data-testid="stMetricValue"] {{ color: var(--sf-primary); font-size: 1.75rem; font-weight: 700; }}
        [data-testid="stMetricDelta"] {{ font-size: 0.8rem; }}
        div[data-testid="stExpander"] {{ background: var(--sf-surface); border: 1px solid var(--sf-border); border-radius: 12px; }}
        div[data-testid="stTabs"] button[role="tab"] {{ color: var(--sf-text-secondary); font-weight: 500; }}
        div[data-testid="stTabs"] button[role="tab"][aria-selected="true"] {{ color: var(--sf-primary-interactive); font-weight: 700; border-bottom-color: var(--sf-brand-teal); }}
        div[data-testid="stTabs"] [data-baseweb="tab-highlight"] {{ background-color: var(--sf-brand-teal); }}
        .smartfood-analysis-container {{ background: var(--sf-surface); border: 1px solid var(--sf-border); border-radius: 14px; padding: 1rem 1.25rem; }}
        .smartfood-note {{
            background: var(--sf-success-background);
            border-left: 4px solid var(--sf-success);
            border-radius: 8px;
            padding: 0.7rem 0.9rem;
            color: var(--sf-text-primary);
            margin: 0.4rem 0 1rem;
        }}
        .smartfood-interpretation {{
            background: var(--sf-surface-secondary);
            border: 1px solid var(--sf-border-strong);
            border-left: 4px solid var(--sf-brand-teal);
            border-radius: 12px;
            padding: 0.85rem 1rem;
            color: var(--sf-text-primary);
            line-height: 1.45;
            margin: 0.65rem 0 1rem;
        }}
        .smartfood-interpretation strong {{ color: var(--sf-primary); }}
        .smartfood-interpretation strong:nth-of-type(3) {{ color: var(--sf-accent); }}
        @media (max-width: 720px) {{ [data-testid="stMetric"] {{ min-height: 5.4rem; padding: 0.7rem; }} }}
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


def render_plotly(figure: go.Figure, **kwargs: object) -> None:
    """Render a Plotly figure with the active SmartFood theme."""
    kwargs.setdefault("use_container_width", True)
    st.plotly_chart(style_plotly(figure), **kwargs)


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
    active = get_theme()
    mean_first = mean <= median
    guides = [
        (mean, f"Media {mean:.1f}", active.chart_mean, "dash", "top left" if mean_first else "top right", -12 if mean_first else 12),
        (median, f"Mediana {median:.1f}", active.chart_median, "solid", "top right" if mean_first else "top left", 12 if mean_first else -12),
    ]
    for value, label, color, dash, x_pos, y_shift in guides:
        if axis == "y":
            figure.add_hline(
                y=value,
                line_color=color,
                line_dash=dash,
                annotation_text=label,
                annotation_position="top left",
                annotation_yshift=y_shift,
            )
        else:
            figure.add_vline(
                x=value,
                line_color=color,
                line_dash=dash,
                annotation_text=label,
                annotation_position=x_pos,
            )
    return figure


def style_boxplot(figure: go.Figure, theme: Theme | None = None) -> go.Figure:
    """Use consistent box, mean and outlier styling."""
    active = theme or get_theme()
    figure.update_traces(
        boxmean=True,
        marker=dict(color=active.chart_box, outliercolor=active.chart_outlier, size=6, line=dict(color=active.chart_outlier, width=1)),
        line=dict(color=active.chart_box_border, width=2),
        selector=dict(type="box"),
    )
    figure.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(symbol="diamond", color=active.chart_mean, size=9), name="Media"))
    figure.add_trace(go.Scatter(x=[None], y=[None], mode="lines", line=dict(color=active.chart_median, width=3), name="Mediana"))
    figure.add_trace(go.Scatter(x=[None], y=[None], mode="markers", marker=dict(symbol="circle", color=active.chart_outlier, size=6), name="Atípicos"))
    figure.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.24), margin=dict(b=60))
    return figure


def establishment_column(df: pd.DataFrame) -> str:
    """Select the active establishment field without mixing inferred and observed data."""
    if (
        df.attrs.get("establishment_mode") == "estimated"
        and "establecimiento_especifico_estimado" in df.columns
    ):
        return "establecimiento_especifico_estimado"
    return "establecimiento_frecuente"
