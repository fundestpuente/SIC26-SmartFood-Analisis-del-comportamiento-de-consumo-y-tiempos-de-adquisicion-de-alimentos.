import plotly.graph_objects as go

from dashboard.styles.theme import get_theme, matplotlib_theme, style_plotly


def test_light_and_dark_tokens_style_plotly_consistently():
    light = get_theme("light")
    dark = get_theme("dark")
    assert light.background == "#F1F5F9"
    assert dark.background == "#0B1220"
    assert style_plotly(go.Figure(), light).layout.paper_bgcolor == light.chart_background
    assert style_plotly(go.Figure(), dark).layout.paper_bgcolor == dark.chart_background


def test_matplotlib_tokens_include_chart_cycle():
    rc = matplotlib_theme(get_theme("dark"))
    assert rc["figure.facecolor"] == "#111C2E"
    assert rc["axes.prop_cycle"].by_key()["color"]
