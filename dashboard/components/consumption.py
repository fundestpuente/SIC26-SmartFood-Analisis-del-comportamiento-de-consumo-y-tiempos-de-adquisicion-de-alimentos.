"""Consumption analyses organized as independent, interpretable tabs."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis.consumption import (
    distribution,
    get_budget_statistics,
    get_consumption_frequency,
    get_establishment_by_faculty,
    get_establishment_preferences,
    get_queue_decisions,
)
from dashboard.components.ui import (
    add_mean_median_lines,
    establishment_column,
    get_theme,
    render_interpretation,
    render_kpi_row,
    render_note,
    render_plotly,
    style_boxplot,
)
from dashboard.styles.theme import establishment_color


def _render_category_chart(table: pd.DataFrame, column: str, title: str, axis_label: str, horizontal: bool = True) -> None:
    if table.empty:
        st.info(f"No hay respuestas válidas para {title.lower()}.")
        return
    n = int(table["count"].sum())
    max_pct = max(float(table["percent"].max()) * 1.18, 10.0)
    if horizontal:
        figure = px.bar(table.sort_values("percent"), x="percent", y=column, orientation="h", text="count", labels={"percent": "Porcentaje (%)", column: axis_label}, title=f"{title} (n={n})")
        figure.update_xaxes(ticksuffix=" %", range=[0, max_pct])
        figure.update_traces(marker_color=get_theme().accent, textposition="outside", hovertemplate="%{y}: %{x:.1f}% (n=%{text})<extra></extra>")
    else:
        figure = px.bar(table, x=column, y="percent", text="count", labels={"percent": "Porcentaje (%)", column: axis_label}, title=f"{title} (n={n})")
        figure.update_yaxes(ticksuffix=" %", range=[0, max_pct])
        figure.update_traces(marker_color=get_theme().accent, textposition="outside", hovertemplate="%{x}: %{y:.1f}% (n=%{text})<extra></extra>")
    figure.update_layout(height=max(300, 45 * len(table)), margin=dict(l=10, r=25, t=55, b=35))
    render_plotly(figure)


def _faculty_distribution(df: pd.DataFrame, column: str) -> pd.DataFrame:
    if not {"facultad", column} <= set(df.columns):
        return pd.DataFrame(columns=["facultad", column, "count", "n_facultad", "percent"])
    valid = df[["facultad", column]].dropna()
    table = valid.groupby(["facultad", column]).size().reset_index(name="count")
    table["n_facultad"] = table.groupby("facultad")["count"].transform("sum")
    table["percent"] = table["count"] / table["n_facultad"] * 100
    return table


def _top_text(table: pd.DataFrame, label_column: str) -> tuple[str, int, float, int]:
    if table.empty:
        return "sin una categoría predominante", 0, float("nan"), 0
    top = table.sort_values(["count", label_column], ascending=[False, True]).iloc[0]
    return str(top[label_column]), int(top["count"]), float(top.get("percent", float("nan"))), int(table["count"].sum())


def _render_budget(df: pd.DataFrame) -> None:
    stats = get_budget_statistics(df)
    if stats["n"] == 0:
        st.info("No hay respuestas válidas de presupuesto para mostrar.")
        return
    render_kpi_row([
        {"label": "Respuestas válidas", "value": stats["n"], "help": "Cantidad de registros con un presupuesto numérico válido."},
        {"label": "Media", "value": f"${stats['mean']:.2f}", "help": "Promedio aritmético del presupuesto declarado por comida."},
        {"label": "Mediana", "value": f"${stats['median']:.2f}", "help": "Valor central del presupuesto (50 % gasta igual o menos)."},
        {"label": "Rango", "value": f"${stats['min']:.2f}–${stats['max']:.2f}", "help": "Mínimo y máximo observado dentro de los filtros activos."},
    ], columns=4)
    values = pd.to_numeric(df["presupuesto_usd"], errors="coerce").dropna()
    left, right = st.columns(2)
    with left:
        figure = px.histogram(values.to_frame("presupuesto_usd"), x="presupuesto_usd", nbins=min(10, max(4, values.nunique())), labels={"presupuesto_usd": "Presupuesto por comida (USD)", "count": "Respuestas"}, title="Distribución del presupuesto por comida")
        add_mean_median_lines(figure, values)
        figure.update_xaxes(tickprefix="$", ticksuffix=" USD")
        figure.update_layout(height=360, bargap=0.08, margin=dict(l=10, r=20, t=55, b=30))
        render_plotly(figure)
    with right:
        box = px.box(values.to_frame("presupuesto_usd"), x="presupuesto_usd", points="suspectedoutliers", labels={"presupuesto_usd": "Presupuesto por comida (USD)"}, title="Rango y valores atípicos")
        style_boxplot(box)
        box.update_xaxes(tickprefix="$", ticksuffix=" USD")
        box.update_layout(height=360, margin=dict(l=10, r=20, t=55, b=55))
        render_plotly(box)
        st.caption("Caja: rango intercuartílico · línea: mediana · marcador: media · rojo: atípicos")
    render_interpretation(
        f"El presupuesto promedio es ${stats['mean']:.2f} y la mediana es ${stats['median']:.2f}, calculados sobre {stats['n']} respuestas válidas.",
        "La comparación entre media y mediana permite observar si unos pocos presupuestos altos o bajos desplazan el promedio.",
        "SmartFood podría permitir comparar alternativas por rango de presupuesto antes de decidir dónde comprar.",
        "El resultado describe el presupuesto declarado y no mide el precio real de cada establecimiento.",
    )


def render_consumption_dashboard(df: pd.DataFrame) -> None:
    st.subheader("Comportamiento de consumo")
    st.caption(f"Muestra activa: n={len(df)}. Los porcentajes usan solo respuestas válidas.")
    budget = get_budget_statistics(df)
    category = get_establishment_preferences(df)
    active_establishment = establishment_column(df)
    days = pd.to_numeric(df.get("dias_compra_alimentos", pd.Series(dtype=float)), errors="coerce").dropna()
    category_name = str(category.iloc[0]["establecimiento_frecuente"]) if not category.empty else "Sin datos"
    render_kpi_row([
        {"label": "Compra semanal media", "value": f"{days.mean():.1f} días" if not days.empty else "Sin datos", "caption": f"n válido={len(days)}" if len(days) != len(df) else None, "help": "Promedio de días por semana que los estudiantes compran alimentos en el campus."},
        {"label": "Presupuesto medio", "value": f"${budget['mean']:.2f}" if budget["n"] else "Sin datos", "help": "Media del presupuesto diario declarado por almuerzo (USD)."},
        {"label": "Presupuesto mediano", "value": f"${budget['median']:.2f}" if budget["n"] else "Sin datos", "help": "Mediana del presupuesto diario declarado, menos sensible a valores extremos."},
        {"label": "Categoría más frecuente", "value": category_name, "help": "Tipo de establecimiento más elegido entre las respuestas válidas."},
    ], columns=4)

    with st.container(border=True):
        st.subheader("Análisis de hábitos de consumo")
        tabs = st.tabs([
            "Presupuesto por comida", "Categoría frecuente", "Establecimiento por facultad",
            "Horario de almuerzo", "Frecuencia de compra", "Método de pago", "Decisiones ante filas",
        ])
        with tabs[0]:
            _render_budget(df)
        with tabs[1]:
            table = get_establishment_preferences(df)
            _render_category_chart(table, "establecimiento_frecuente", "Categoría de establecimiento frecuente", "Categoría")
            label, count, pct, n = _top_text(table, "establecimiento_frecuente")
            render_interpretation(f"La categoría con más respuestas es «{label}», con {count} de {n} respuestas válidas ({pct:.1f}%)." if n else "No hay respuestas válidas.", "La distribución resume preferencias declaradas y no equivale a un conteo de ventas o demanda observada.", "La plataforma puede priorizar la consulta de menú de las categorías con mayor interés declarado.")
        with tabs[2]:
            table = _faculty_distribution(df, active_establishment) if active_establishment != "establecimiento_frecuente" else get_establishment_by_faculty(df)
            if active_establishment == "establecimiento_especifico_estimado":
                render_note("Los establecimientos específicos se estiman por facultad para el ejercicio de aprendizaje; no son respuestas observadas.")
            if table.empty:
                st.info("No hay pares válidos de facultad y establecimiento.")
            else:
                table = table.copy()
                table["facultad_n"] = table["facultad"] + " (n=" + table["n_facultad"].astype(str) + ")"
                color_map = {str(value): establishment_color(value) for value in table[active_establishment].dropna().unique()}
                figure = px.bar(table, x="percent", y="facultad_n", color=active_establishment, color_discrete_map=color_map, orientation="h", barmode="stack", labels={"percent": "Porcentaje dentro de la facultad (%)", "facultad_n": "Facultad"}, title="Establecimientos frecuentados por facultad")
                figure.update_xaxes(ticksuffix=" %")
                figure.update_layout(height=max(320, 55 * table["facultad"].nunique()), margin=dict(l=10, r=20, t=55, b=30))
                render_plotly(figure)
                top = table.sort_values("count", ascending=False).iloc[0]
                render_interpretation(f"La combinación con más respuestas es {top['facultad']}–{top[active_establishment]}, con {int(top['count'])} respuestas.", "Las proporciones se calculan dentro de cada facultad, por lo que permiten comparar preferencias relativas entre grupos de distinto tamaño.", "SmartFood podría validar primero los establecimientos cercanos a las facultades con mayor concentración de respuestas.", "Las celdas pequeñas pueden producir porcentajes inestables; además, el dato específico puede ser estimado.")
        with tabs[3]:
            table = distribution(df, "hora_almuerzo").sort_values("hora_almuerzo")
            _render_category_chart(table, "hora_almuerzo", "Horario habitual de almuerzo", "Hora", horizontal=False)
            label, count, pct, n = _top_text(table, "hora_almuerzo")
            render_interpretation(f"El intervalo horario con mayor concentración de respuestas es «{label}», con {count} de {n} ({pct:.1f}%)." if n else "No hay respuestas válidas.", "Esto identifica el horario declarado con mayor concentración, pero no mide por sí solo la demanda real ni el tamaño de las filas.", "El intervalo puede orientar la priorización de información de tiempos y menús en la aplicación.")
        with tabs[4]:
            table = get_consumption_frequency(df).sort_values("dias_compra_alimentos")
            _render_category_chart(table, "dias_compra_alimentos", "Frecuencia semanal de compra", "Días por semana", horizontal=False)
            label, count, pct, n = _top_text(table, "dias_compra_alimentos")
            render_interpretation(f"La frecuencia más común es {label} días por semana, con {count} de {n} respuestas ({pct:.1f}%)." if n else "No hay respuestas válidas.", "La variable describe la frecuencia declarada de compra dentro del campus, no el número exacto de comidas consumidas.", "SmartFood puede usar este patrón para estimar la recurrencia de uso esperada y diseñar recordatorios no invasivos.")
        with tabs[5]:
            table = distribution(df, "metodo_pago")
            _render_category_chart(table, "metodo_pago", "Método de pago habitual", "Método")
            label, count, pct, n = _top_text(table, "metodo_pago")
            render_interpretation(f"El método más reportado es «{label}», con {count} de {n} respuestas válidas ({pct:.1f}%)." if n else "No hay respuestas válidas.", "La distribución refleja preferencias declaradas y puede incluir más de un método si la pregunta lo permitía.", "La priorización de medios de pago debería comenzar por los métodos con mayor aceptación observada.")
        with tabs[6]:
            table = get_queue_decisions(df)
            _render_category_chart(table, "decision_ante_fila", "Decisiones ante filas largas", "Decisión")
            label, count, pct, n = _top_text(table, "decision_ante_fila")
            render_interpretation(f"La decisión más frecuente ante una fila larga es «{label}», con {count} de {n} respuestas ({pct:.1f}%)." if n else "No hay respuestas válidas.", "El resultado muestra cómo dicen reaccionar los estudiantes ante una restricción de tiempo; no observa su conducta en tiempo real.", "La plataforma puede mostrar alternativas cercanas y tiempos estimados para facilitar una decisión informada.")


def render(df: pd.DataFrame) -> None:
    render_consumption_dashboard(df)
