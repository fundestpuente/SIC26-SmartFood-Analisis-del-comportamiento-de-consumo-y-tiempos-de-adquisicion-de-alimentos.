import plotly.graph_objects as go

from dashboard.styles.theme import get_theme, matplotlib_theme, style_plotly


def test_dashboard_uses_one_stable_light_theme():
    theme = get_theme()
    assert theme.name == "light"
    assert get_theme("dark") is theme
    assert theme.background == "#F1F5F9"
    assert style_plotly(go.Figure(), theme).layout.paper_bgcolor == theme.chart_background


def test_matplotlib_tokens_include_chart_cycle():
    rc = matplotlib_theme(get_theme())
    assert rc["figure.facecolor"] == "#FFFFFF"
    assert rc["axes.prop_cycle"].by_key()["color"]
