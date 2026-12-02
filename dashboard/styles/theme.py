"""Single Light Mode design tokens for SmartFood Analytics.

SmartFood intentionally uses one stable light theme. Keeping the tokens in one
module still gives every page a shared visual language without exposing a theme
switch that is not part of the product interface.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import matplotlib as mpl
import plotly.graph_objects as go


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

CATEGORICAL_LIGHT = ("#2563EB", "#0284C7", "#0D9488", "#059669", "#6366F1", "#D97706", "#7C3AED", "#64748B")
HEATMAP_LIGHT = ("#EFF6FF", "#BFDBFE", "#7DD3FC", "#38BDF8", "#0EA5E9", "#0284C7", "#155E75", "#134E4A")
ESTABLISHMENT_LIGHT = {
    "Comedor CELEX": "#2563EB", "Fresh Food Lab": "#0D9488", "Date el Gusto UNI": "#0284C7", "Delifoodies": "#6366F1",
    "Comedor FADCOM": "#059669", "FEPOL": "#D97706", "Naturíssimo": "#7C3AED", "Sweet & Coffee": "#92400E", "Otros": "#64748B",
}

LIGHT_THEME = Theme("light", LIGHT_COLORS, CATEGORICAL_LIGHT, HEATMAP_LIGHT, ESTABLISHMENT_LIGHT)


def current_theme_name() -> str:
    """Return the only supported application theme."""
    return "light"


def get_theme(name: str | None = None) -> Theme:
    """Return Light Mode; ``name`` remains accepted for compatibility."""
    return LIGHT_THEME


def establishment_color(label: object, theme: Theme | None = None) -> str:
    active = theme or LIGHT_THEME
    return active.establishments.get(str(label), active.establishments["Otros"])


def style_plotly(figure: go.Figure, theme: Theme | None = None) -> go.Figure:
    """Apply the stable Light Mode chart styling."""
    active = theme or LIGHT_THEME
    figure.update_layout(
        template="plotly_white",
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
    """Return rcParams for local Matplotlib/Seaborn contexts."""
    active = theme or LIGHT_THEME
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
