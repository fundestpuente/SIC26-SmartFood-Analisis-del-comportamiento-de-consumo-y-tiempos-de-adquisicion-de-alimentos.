"""Overview page: explain the problem before showing detail."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analysis.consumption import get_budget_statistics, get_queue_decisions
from src.analysis.impact import analyze_academic_impact, analyze_food_behavior, analyze_technology_acceptance
from src.metrics import calculate_acquisition_time
from dashboard.components.ui import get_theme, render_interpretation, render_kpi_row, render_note, render_plotly


ESTABLISHMENTS_CONTEXT = pd.DataFrame([
    ["Comedor CELEX", "Alta afluencia y filas en almuerzo (observación preliminar)."],
    ["Fresh Food Lab", "Alta afluencia y filas en almuerzo (observación preliminar)."],
    ["Date el Gusto UNI", "Comida rápida, combos y snacks (observación preliminar)."],
    ["Delifoodies", "Recibe estudiantes, incluido prepolitécnico (observación preliminar)."],
    ["Comedor FADCOM", "Frecuentado principalmente por estudiantes de FADCOM (observación preliminar)."],
    ["FEPOL", "Alternativa de comida rápida con afluencia moderada (observación preliminar)."],
    ["Naturíssimo", "Alternativa durante períodos amplios de la jornada (observación preliminar)."],
    ["Sweet & Coffee", "Alternativa para consumir durante la jornada (observación preliminar)."],
], columns=["Establecimiento", "Contexto preliminar"])


def _time_budget_figure(df: pd.DataFrame) -> tuple[go.Figure | None, dict[str, float] | None]:
    columns = ["tiempo_disponible_min", "tiempo_desplazamiento_min", "tiempo_fila_min", "tiempo_entrega_min"]
    if not all(column in df for column in columns):
        return None, None
    values = df[columns].apply(pd.to_numeric, errors="coerce").dropna()
    values = values[values["tiempo_disponible_min"] > 0]
    if values.empty:
        return None, None
    total = values[["tiempo_desplazamiento_min", "tiempo_fila_min", "tiempo_entrega_min"]].sum(axis=1)
    remaining = values["tiempo_disponible_min"] - total
    mean_available, mean_total = float(values["tiempo_disponible_min"].mean()), float(total.mean())
    mean_remaining, mean_deficit = float(remaining.clip(lower=0).mean()), float((-remaining.clip(upper=0)).mean())
    labels = ["Desplazamiento", "Fila", "Entrega"]
    means = [float(values[column].mean()) for column in ["tiempo_desplazamiento_min", "tiempo_fila_min", "tiempo_entrega_min"]]
    labels.append("Déficit" if mean_deficit > 0 else "Tiempo restante")
    means.append(mean_deficit if mean_deficit > 0 else mean_remaining)
    theme = get_theme()
    colors = [theme.chart_whisker, theme.primary_interactive, theme.secondary, theme.danger if mean_deficit > 0 else theme.border_strong]
    figure = go.Figure()
    for label, value, color in zip(labels, means, colors):
        figure.add_bar(y=["Promedio por estudiante"], x=[value], name=label, orientation="h", marker_color=color, hovertemplate=f"{label}: %{{x:.1f}} min<extra></extra>")
    figure.add_vline(x=mean_available, line_color=theme.text_primary, line_dash="dash", annotation_text=f"Disponible: {mean_available:.1f} min", annotation_position="top")
    figure.update_layout(barmode="stack", height=285, margin=dict(l=20, r=25, t=65, b=55), title="El tiempo de adquirir alimentos consume parte del descanso académico", xaxis_title="Minutos por estudiante", yaxis_title="", legend=dict(orientation="h", y=-0.30, x=0, title_text=""))
    return figure, {"n": float(len(values)), "mean_available": mean_available, "mean_total": mean_total, "mean_deficit": mean_deficit, "over_available_pct": float((remaining < 0).mean() * 100)}


def render(df: pd.DataFrame) -> None:
    st.header("Resumen general")
    st.caption("Una lectura rápida del tiempo, el consumo y las decisiones que motivan SmartFood.")
    st.caption(f"Muestra activa: n={len(df)} estudiantes")
    budget = get_budget_statistics(df)
    academic = analyze_academic_impact(df)["any"]
    order = analyze_technology_acceptance(df)["advance_order"]
    food = analyze_food_behavior(df)
    total = calculate_acquisition_time(df)
    wait = pd.to_numeric(df.get("tiempo_fila_min", pd.Series(dtype=float)), errors="coerce").dropna()
    satisfaction = pd.to_numeric(df.get("satisfaccion_actual", pd.Series(dtype=float)), errors="coerce").dropna()
    render_kpi_row([
        {"label": "Estudiantes analizados", "value": len(df), "help": "Cantidad total de registros incluidos tras aplicar los filtros actuales."},
        {"label": "Facultades representadas", "value": int(df["facultad"].nunique()), "help": "Número de facultades distintas de ESPOL presentes en la selección."},
        {"label": "Presupuesto promedio", "value": f"${budget['mean']:.2f}" if budget["n"] else "Sin datos", "caption": f"n válido={budget['n']}" if budget["n"] != len(df) else None, "help": "Media del presupuesto diario declarado por comida (USD)."},
        {"label": "Espera promedio", "value": f"{wait.mean():.1f} min" if not wait.empty else "Sin datos", "caption": f"n válido={len(wait)}" if len(wait) != len(df) else None, "help": "Promedio de minutos en fila reportados para adquirir alimentos."},
        {"label": "Adquisición promedio", "value": f"{total.mean():.1f} min" if total.count() else "Sin datos", "caption": f"n válido={total.count()}" if total.count() != len(df) else None, "help": "Suma media de desplazamiento, espera en fila y entrega del pedido."},
        {"label": "Satisfacción promedio", "value": f"{satisfaction.mean():.1f}/5" if not satisfaction.empty else "Sin datos", "caption": f"n válido={len(satisfaction)}" if len(satisfaction) != len(df) else None, "help": "Calificación media de satisfacción actual en escala de 1 (muy baja) a 5 (muy alta)."},
        {"label": "Afectación académica", "value": f"{academic['percent']:.1f}%" if academic["n"] else "Sin datos", "caption": f"n válido={academic['n']}" if academic["n"] != len(df) else None, "help": "Porcentaje que reporta retrasos, faltas a clase o ambos eventos por demoras."},
        {"label": "Pedido anticipado favorable", "value": f"{order['percent']:.1f}%" if order["n"] else "Sin datos", "caption": f"n válido={order['n']}" if order["n"] != len(df) else None, "help": "Proporción que responde «Probablemente sí» o «Definitivamente sí» a pedir por adelantado."},
    ], columns=4)

    figure, stats = _time_budget_figure(df)
    st.subheader("¿Cuánto tiempo se dedica a conseguir alimentos?")
    if figure is None or stats is None:
        st.info("No hay un conjunto completo de tiempos para construir esta comparación.")
    else:
        render_plotly(figure)
        if stats["mean_deficit"] > 0:
            render_note(f"En {stats['over_available_pct']:.1f}% de las {int(stats['n'])} respuestas válidas, la adquisición supera el tiempo disponible; el déficit promedio es de {stats['mean_deficit']:.1f} min.")
        else:
            render_note(f"En las {int(stats['n'])} respuestas válidas, la adquisición usa en promedio {stats['mean_total']:.1f} de {stats['mean_available']:.1f} min disponibles.")
        render_interpretation(f"La adquisición total media es {stats['mean_total']:.1f} minutos frente a {stats['mean_available']:.1f} disponibles; {stats['over_available_pct']:.1f}% presenta déficit.", "La barra segmentada descompone desplazamiento, fila y entrega para mostrar cuánto del intervalo entre clases se usa en conseguir alimentos.", "SmartFood puede priorizar información de tiempos y alternativas de retiro para apoyar decisiones con poco margen.", "Los promedios usan las mismas respuestas completas y no prueban efectos académicos.")

    left, right = st.columns(2)
    with left:
        st.subheader("¿Qué ocurre ante una fila larga?")
        queue = get_queue_decisions(df)
        if queue.empty:
            st.info("No hay respuestas válidas.")
        else:
            fig = px.bar(queue, x="percent", y="decision_ante_fila", orientation="h", text="count")
            max_q = max(float(queue["percent"].max()) * 1.18, 10.0)
            fig.update_traces(textposition="outside", hovertemplate="%{y}: %{x:.1f}% (n=%{text})<extra></extra>")
            fig.update_layout(height=280, margin=dict(l=10, r=25, t=20, b=20), xaxis_title="Porcentaje", yaxis_title="")
            fig.update_xaxes(ticksuffix=" %", range=[0, max_q])
            render_plotly(fig)
            top = queue.sort_values("count", ascending=False).iloc[0]
            render_interpretation(f"La reacción más frecuente ante una fila larga es «{top['decision_ante_fila']}», con {int(top['count'])} respuestas.", "La gráfica representa decisiones declaradas y no un registro observado.", "Mostrar alternativas de establecimientos y tiempos puede facilitar una decisión informada.")
    with right:
        st.subheader("¿Qué señales refuerzan el problema?")
        signals = pd.DataFrame({"Señal": ["Sustitución por snacks", "Omisión del almuerzo", "Pedido anticipado favorable"], "Porcentaje": [food["snacks"]["percent"], food["omission"]["percent"], order["percent"]]}).dropna()
        if signals.empty:
            st.info("No hay señales válidas.")
        else:
            fig = px.bar(signals, x="Porcentaje", y="Señal", orientation="h", text_auto=".1f")
            max_s = max(float(signals["Porcentaje"].max()) * 1.18, 10.0)
            fig.update_traces(textposition="outside", hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
            fig.update_layout(height=280, margin=dict(l=10, r=25, t=20, b=20), xaxis_title="Porcentaje", yaxis_title="")
            fig.update_xaxes(ticksuffix=" %", range=[0, max_s])
            render_plotly(fig)
            top_signal = signals.sort_values("Porcentaje", ascending=False).iloc[0]
            render_interpretation(f"La señal porcentual más alta en el conjunto filtrado es «{top_signal['Señal']}» ({top_signal['Porcentaje']:.1f}%).", "Las señales contextualizan la problemática, sin interpretarlas como causas.", "SmartFood puede usarlas para priorizar hipótesis de diseño y posteriores mediciones.")
    with st.expander("Establecimientos de alimentación del campus"):
        st.caption("Contexto inicial aportado por el equipo. Estas observaciones deben contrastarse con los datos y no representan conteos de la encuesta.")
        st.dataframe(ESTABLISHMENTS_CONTEXT, hide_index=True, use_container_width=True)
