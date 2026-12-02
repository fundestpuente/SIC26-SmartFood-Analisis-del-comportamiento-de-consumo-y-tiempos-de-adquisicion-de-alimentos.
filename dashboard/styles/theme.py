"""Central design tokens and chart styling for SmartFood Analytics.

The tokens intentionally describe SmartFood's visual language rather than claiming
to be an official ESPOL brand guide.  Components consume semantic tokens so a
theme change does not require page-specific HEX values.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import matplotlib as mpl
import plotly.graph_objects as go
import streamlit as st


@dataclass(frozen=True)
class Theme:
    name: str
    colors: dict[str, str]
    categorical: tuple[str, ...]
    heatmap: tuple[str, ...]
    establishments: dict[str, str]

    def __getattr__(self, key: str) -> str:
        try:
            return self.colors[key]
        except KeyError as exc:
            raise AttributeError(key) from exc


LIGHT_COLORS = {
    "brand_navy": "#123B70", "brand_blue": "#2563EB", "brand_sky": "#38BDF8",
    "brand_emerald": "#10B981", "brand_teal": "#0D9488", "brand_deep_navy": "#0F172A",
    "background": "#F1F5F9", "surface": "#FFFFFF", "surface_secondary": "#E8F1FA", "surface_hover": "#E2E8F0",
    "border": "#D8E2EC", "border_strong": "#CBD5E1", "text_primary": "#0F172A", "text_secondary": "#475569", "text_muted": "#64748B",
    "primary": "#123B70", "primary_interactive": "#1D4ED8", "primary_hover": "#1E40AF", "primary_soft": "#DBEAFE", "secondary": "#0284C7",
    "accent": "#047857", "accent_hover": "#065F46", "accent_soft": "#D1FAE5", "teal": "#0F766E",
    "sidebar_background": "#123B70", "sidebar_surface": "#1B487D", "sidebar_active": "#28578E", "sidebar_text": "#F8FAFC", "sidebar_text_secondary": "#BFDBFE",
    "success": "#047857", "success_background": "#ECFDF5", "warning": "#B45309", "warning_background": "#FFFBEB", "danger": "#B91C1C", "danger_background": "#FEF2F2", "info": "#1D4ED8", "info_background": "#EFF6FF",
    "chart_grid": "#E2E8F0", "chart_text": "#475569", "chart_background": "#FFFFFF", "chart_missing": "#E2E8F0",
    "chart_mean": "#B45309", "chart_median": "#123B70", "chart_box": "#38BDF8", "chart_box_border": "#2563EB", "chart_whisker": "#64748B", "chart_outlier": "#DC2626",
}

DARK_COLORS = {
    "brand_navy": "#123B70", "brand_blue": "#60A5FA", "brand_sky": "#38BDF8", "brand_emerald": "#34D399", "brand_teal": "#2DD4BF", "brand_deep_navy": "#0F172A",
    "background": "#0B1220", "surface": "#111C2E", "surface_secondary": "#18263A", "surface_hover": "#20324A", "border": "#2B3B52", "border_strong": "#40536C",
    "text_primary": "#F1F5F9", "text_secondary": "#A3B3C7", "text_muted": "#94A3B8", "primary": "#60A5FA", "primary_interactive": "#3B82F6", "primary_hover": "#93C5FD", "primary_soft": "#1E3A5F", "secondary": "#38BDF8",
    "accent": "#34D399", "accent_hover": "#6EE7B7", "accent_soft": "#123A32", "teal": "#2DD4BF", "sidebar_background": "#0D192C", "sidebar_surface": "#14253D", "sidebar_active": "#203B60", "sidebar_text": "#F1F5F9", "sidebar_text_secondary": "#A3B3C7",
    "success": "#34D399", "success_background": "#10352C", "warning": "#FBBF24", "warning_background": "#3A2A16", "danger": "#F87171", "danger_background": "#3B1F2A", "info": "#60A5FA", "info_background": "#172D4D",
    "chart_grid": "#2B3B52", "chart_text": "#A3B3C7", "chart_background": "#111C2E", "chart_missing": "#253348",
    "chart_mean": "#FBBF24", "chart_median": "#E2E8F0", "chart_box": "#2563EB", "chart_box_border": "#60A5FA", "chart_whisker": "#94A3B8", "chart_outlier": "#F87171",
}

CATEGORICAL_LIGHT = ("#2563EB", "#0284C7", "#0D9488", "#059669", "#6366F1", "#D97706", "#7C3AED", "#64748B")
CATEGORICAL_DARK = ("#60A5FA", "#38BDF8", "#2DD4BF", "#34D399", "#818CF8", "#FBBF24", "#A78BFA", "#94A3B8")
HEATMAP_LIGHT = ("#EFF6FF", "#BFDBFE", "#7DD3FC", "#38BDF8", "#0EA5E9", "#0284C7", "#155E75", "#134E4A")
HEATMAP_DARK = ("#172554", "#1E3A8A", "#1D4ED8", "#2563EB", "#0284C7", "#0891B2", "#14B8A6", "#5EEAD4")

ESTABLISHMENT_LIGHT = {
    "Comedor CELEX": "#2563EB", "Fresh Food Lab": "#0D9488", "Date el Gusto UNI": "#0284C7", "Delifoodies": "#6366F1",
    "Comedor FADCOM": "#059669", "FEPOL": "#D97706", "Naturíssimo": "#7C3AED", "Sweet & Coffee": "#92400E", "Otros": "#64748B",
}
ESTABLISHMENT_DARK = {
    "Comedor CELEX": "#60A5FA", "Fresh Food Lab": "#2DD4BF", "Date el Gusto UNI": "#38BDF8", "Delifoodies": "#818CF8",
    "Comedor FADCOM": "#34D399", "FEPOL": "#FBBF24", "Naturíssimo": "#A78BFA", "Sweet & Coffee": "#FDBA74", "Otros": "#94A3B8",
}

THEMES = {
    "light": Theme("light", LIGHT_COLORS, CATEGORICAL_LIGHT, HEATMAP_LIGHT, ESTABLISHMENT_LIGHT),
    "dark": Theme("dark", DARK_COLORS, CATEGORICAL_DARK, HEATMAP_DARK, ESTABLISHMENT_DARK),
}


def current_theme_name() -> str:
    """Read the public Streamlit theme context when it is available.

    In bare Python/test execution Streamlit has no browser context, so light is
    the deterministic fallback. The native Settings > Theme selector remains the
    source of truth in a running app.
    """
    try:
        context_theme: Any = getattr(st.context, "theme", {})
        name = context_theme.get("type") if hasattr(context_theme, "get") else None
        if name in THEMES:
            return name
    except Exception:
        pass
    return "light"


def get_theme(name: str | None = None) -> Theme:
    return THEMES.get(name or current_theme_name(), THEMES["light"])


def establishment_color(label: object, theme: Theme | None = None) -> str:
    active = theme or get_theme()
    return active.establishments.get(str(label), active.establishments["Otros"])


def style_plotly(figure: go.Figure, theme: Theme | None = None) -> go.Figure:
    """Apply synchronized chart backgrounds, text, grid and categorical colors."""
    active = theme or get_theme()
    figure.update_layout(
        template="plotly_dark" if active.name == "dark" else "plotly_white",
        paper_bgcolor=active.chart_background,
        plot_bgcolor=active.chart_background,
        font=dict(color=active.chart_text, family="Inter, Source Sans 3, sans-serif"),
        colorway=list(active.categorical),
        legend=dict(font=dict(color=active.chart_text)),
    )
    figure.update_xaxes(gridcolor=active.chart_grid, linecolor=active.border, zerolinecolor=active.chart_grid, tickfont=dict(color=active.chart_text), title_font=dict(color=active.chart_text))
    figure.update_yaxes(gridcolor=active.chart_grid, linecolor=active.border, zerolinecolor=active.chart_grid, tickfont=dict(color=active.chart_text), title_font=dict(color=active.chart_text))
    return figure


def matplotlib_theme(theme: Theme | None = None) -> dict[str, Any]:
    """Return rcParams for a local Matplotlib/Seaborn context."""
    active = theme or get_theme()
    return {
        "figure.facecolor": active.chart_background,
        "axes.facecolor": active.chart_background,
        "axes.edgecolor": active.border,
        "axes.labelcolor": active.chart_text,
        "axes.titlecolor": active.text_primary,
        "xtick.color": active.chart_text,
        "ytick.color": active.chart_text,
        "text.color": active.text_primary,
        "grid.color": active.chart_grid,
        "legend.facecolor": active.surface,
        "legend.edgecolor": active.border,
        "axes.prop_cycle": mpl.cycler(color=list(active.categorical)),
        "font.family": "sans-serif",
    }
