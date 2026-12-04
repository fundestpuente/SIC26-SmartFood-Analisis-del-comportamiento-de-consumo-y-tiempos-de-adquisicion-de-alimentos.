"""Impact and technology pages with independent, dynamic analysis tabs."""
from __future__ import annotations

import math

import pandas as pd
import plotly.express as px
import streamlit as st

from src.analysis.impact import analyze_academic_impact, analyze_food_behavior, analyze_impact_cross_tabs, analyze_technology_acceptance
from dashboard.components.ui import render_interpretation, render_kpi_row, render_plotly


def _show_origin(df: pd.DataFrame) -> None:
    if "origen_datos" in df:
        origins = df["origen_datos"].dropna().astype(str).str.strip()
        if not origins.empty:
            st.caption("Origen declarado en el archivo: " + ", ".join(sorted(origins.unique())))


def _percent(value: float) -> str:
    return "Sin datos" if value is None or (isinstance(value, float) and math.isnan(value)) else f"{value:.1f}%"


def _single_rate_chart(title: str, result: dict, label: str) -> None:
    if not result["n"]:
        st.info(f"No hay respuestas válidas para {label.lower()}.")
        return
    table = pd.DataFrame({"Indicador": [label], "Porcentaje": [result["percent"]]})
    figure = px.bar(table, x="Porcentaje", y="Indicador", orientation="h", text_auto=".1f", title=title)
    figure.update_traces(textposition="outside", hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
    figure.update_xaxes(ticksuffix=" %", range=[0, 108])
    figure.update_layout(height=260, margin=dict(l=10, r=25, t=55, b=30))
    render_plotly(figure)


def _cross_tab(title: str, table: pd.DataFrame) -> None:
    with st.expander(title, expanded=False):
        if table.empty:
            st.info("No hay pares de respuestas válidas para esta comparación.")
            return
        st.caption("Porcentajes dentro de cada intervalo de tiempo (n = pares válidos). Asociación descriptiva; no implica causalidad.")
        st.dataframe(table.rename(columns={"tiempo": "Tiempo", "respuesta": "Respuesta", "count": "Conteo", "n": "n del grupo", "percent": "Porcentaje del grupo"}), hide_index=True, use_container_width=True)


def render_food(df: pd.DataFrame) -> None:
    st.header("Impacto académico y alimentario")
    st.caption(f"Muestra activa: n={len(df)}. Las asociaciones son descriptivas y no prueban causalidad.")
    _show_origin(df)
    food = analyze_food_behavior(df)
    academic = analyze_academic_impact(df)
    render_kpi_row([
        {"label": "Sustituyen por snacks", "value": _percent(food["snacks"]["percent"]), "caption": f"n={food['snacks']['n']}", "help": "Porcentaje que reemplaza su almuerzo por snacks «A veces», «Frecuentemente» o «Siempre»."},
        {"label": "Omiten el almuerzo", "value": _percent(food["omission"]["percent"]), "caption": f"n={food['omission']['n']}", "help": "Porcentaje que omite el almuerzo «A veces», «Frecuentemente» o «Siempre»."},
        {"label": "Reportan retrasos", "value": _percent(academic["delay"]["percent"]), "caption": f"n={academic['delay']['n']}", "help": "Porcentaje que declara haber llegado tarde a clase por demoras al almorzar."},
        {"label": "Alguna afectación académica", "value": _percent(academic["any"]["percent"]), "caption": f"n={academic['any']['n']}", "help": "Unión sin duplicados de estudiantes que reportaron retraso, falta a clases o ambos."},
    ], columns=4)

    with st.container(border=True):
        st.subheader("Análisis del impacto académico y alimentario")
        tabs = st.tabs(["Snacks", "Omisión del almuerzo", "Retrasos", "Inasistencias", "Afectación general", "Satisfacción", "Relaciones y comparaciones"])
        with tabs[0]:
            _single_rate_chart("Sustitución del almuerzo por snacks", food["snacks"], "Sustitución por snacks")
            render_interpretation(f"{_percent(food['snacks']['percent'])} de {food['snacks']['n']} respuestas válidas reportan sustituir el almuerzo por snacks con frecuencia favorable.", "El indicador resume una decisión alimentaria declarada ante restricciones de tiempo u otras circunstancias.", "SmartFood podría comparar opciones rápidas, sin asumir que una recomendación eliminará la sustitución.")
        with tabs[1]:
            _single_rate_chart("Omisión del almuerzo", food["omission"], "Omisión del almuerzo")
            render_interpretation(f"{_percent(food['omission']['percent'])} de {food['omission']['n']} respuestas válidas reportan omitir el almuerzo con frecuencia favorable.", "La omisión representa una conducta declarada y puede tener motivos que este análisis no distingue.", "La plataforma podría priorizar avisos de alternativas disponibles cuando el tiempo sea limitado.")
        with tabs[2]:
            _single_rate_chart("Retrasos académicos reportados", academic["delay"], "Retrasos a clases")
            render_interpretation(f"{_percent(academic['delay']['percent'])} de {academic['delay']['n']} respuestas válidas reportan retrasos.", "El resultado indica una asociación reportada entre la experiencia de compra y el inicio de clases, no una causa comprobada.", "SmartFood puede mostrar tiempos de adquisición para apoyar la planificación personal.")
        with tabs[3]:
            _single_rate_chart("Inasistencias reportadas", academic["absence"], "Inasistencias")
            render_interpretation(f"{_percent(academic['absence']['percent'])} de {academic['absence']['n']} respuestas válidas reportan inasistencias.", "La métrica se calcula solo con respuestas válidas a la pregunta correspondiente.", "Conviene tratar este resultado como señal para una investigación posterior, no como efecto atribuido al servicio.")
        with tabs[4]:
            table = pd.DataFrame({"Indicador": ["Retrasos a clases", "Inasistencias", "Alguna afectación"], "Porcentaje": [academic["delay"]["percent"], academic["absence"]["percent"], academic["any"]["percent"]]})
            table = table.dropna(subset=["Porcentaje"])
            if table.empty:
                st.info("No hay respuestas académicas válidas.")
            else:
                figure = px.bar(table, x="Porcentaje", y="Indicador", orientation="h", text_auto=".1f", title="Afectación académica reportada")
                figure.update_traces(textposition="outside", hovertemplate="%{y}: %{x:.1f}%<extra></extra>")
                figure.update_xaxes(ticksuffix=" %", range=[0, 108])
                figure.update_layout(height=320, margin=dict(l=10, r=25, t=55, b=30))
                render_plotly(figure)
                render_interpretation(f"La afectación académica general es {_percent(academic['any']['percent'])} sobre {academic['any']['n']} pares de respuestas válidas.", "El indicador general cuenta una persona una sola vez cuando reporta retraso, inasistencia o ambos.", "Esta lectura puede orientar qué tan importante sería mostrar una estimación temporal antes de comprar.", "Los porcentajes tienen denominadores específicos; no deben sumarse entre sí.")
        with tabs[5]:
            satisfaction = food["satisfaction"]
            if satisfaction.empty:
                st.info("No hay respuestas válidas de satisfacción.")
            else:
                figure = px.bar(satisfaction, x="satisfaccion_actual", y="count", text="count", title="Satisfacción actual", labels={"satisfaccion_actual": "Puntuación (1–5)", "count": "Respuestas"})
                figure.update_layout(height=320, margin=dict(l=10, r=20, t=55, b=30))
                render_plotly(figure)
                with st.expander("Ver datos detallados"):
                    st.dataframe(satisfaction, hide_index=True, use_container_width=True)
                top = satisfaction.sort_values("count", ascending=False).iloc[0]
                render_interpretation(f"La puntuación más frecuente es {top['satisfaccion_actual']}, con {int(top['count'])} respuestas.", "La distribución permite observar satisfacción declarada, no una evaluación causal del tiempo de espera.", "Puede servir como línea base para comparar futuras mejoras del servicio.")
        with tabs[6]:
            cross = analyze_impact_cross_tabs(df)
            _cross_tab("Tiempo disponible y omisión del almuerzo", cross["available_by_omission"])
            _cross_tab("Tiempo disponible y decisión ante la fila", cross["available_by_queue_decision"])
            _cross_tab("Tiempo total de adquisición y retrasos", cross["total_by_delay"])
            render_interpretation("Las tablas detalladas muestran pares válidos por intervalo de tiempo.", "Sirven para explorar relaciones descriptivas entre disponibilidad, decisiones y resultados académicos.", "SmartFood podría usar estas relaciones para formular hipótesis y definir futuras mediciones, no para afirmar efectos.", "Las tablas no prueban causalidad y pueden contener grupos pequeños.")


def render_technology(df: pd.DataFrame) -> None:
    st.header("Aceptación tecnológica declarada")
    st.caption(f"Muestra activa: n={len(df)}. Se mide disposición declarada, no adopción real.")
    _show_origin(df)
    result = analyze_technology_acceptance(df)
    render_kpi_row([
        {"label": "Pedido anticipado favorable", "value": _percent(result["advance_order"]["percent"]), "caption": f"n={result['advance_order']['n']}", "help": "Porcentaje que responde «Probablemente sí» o «Definitivamente sí» a pedir con anticipación."},
        {"label": "Pago anticipado favorable", "value": _percent(result["advance_payment"]["percent"]), "caption": f"n={result['advance_payment']['n']}", "help": "Porcentaje que acepta explícitamente pagar por adelantado («Sí»)."},
        {"label": "Conocen los menús", "value": _percent(result["menu_awareness"]["percent"]), "caption": f"n={result['menu_awareness']['n']}", "help": "Porcentaje que conoce la sección de menús en Mi ESPOL."},
        {"label": "Consultan menús digitales", "value": _percent(result["menu_consultation"]["percent"]), "caption": f"n={result['menu_consultation']['n']}", "help": "Porcentaje que declara consultar menús digitales antes de decidir dónde almorzar."},
    ], columns=4)

    with st.container(border=True):
        st.subheader("Análisis de aceptación tecnológica")
        tabs = st.tabs(["Conocimiento de menús", "Consulta de menús", "Pedidos anticipados", "Pagos anticipados", "Preferencia de plataforma", "Funcionalidades solicitadas"])
        with tabs[0]:
            _single_rate_chart("Conocimiento de menús digitales", result["menu_awareness"], "Conocen los menús")
            render_interpretation(f"{_percent(result['menu_awareness']['percent'])} de {result['menu_awareness']['n']} respuestas válidas indican conocer los menús.", "El indicador mide conocimiento declarado de la información disponible.", "La plataforma podría hacer más visible la información existente antes de añadir funciones nuevas.")
        with tabs[1]:
            _single_rate_chart("Consulta de menús digitales", result["menu_consultation"], "Consultan menús digitales")
            render_interpretation(f"{_percent(result['menu_consultation']['percent'])} de {result['menu_consultation']['n']} respuestas válidas indican consultar menús digitales.", "Conocer un menú y consultarlo son comportamientos distintos y deben interpretarse por separado.", "La facilidad de acceso y actualización del menú puede ser un foco de diseño.")
        with tabs[2]:
            _single_rate_chart("Interés en pedidos anticipados", result["advance_order"], "Pedido anticipado favorable")
            render_interpretation(f"{_percent(result['advance_order']['percent'])} de {result['advance_order']['n']} respuestas válidas expresan una disposición favorable.", "El resultado representa intención declarada, no uso efectivo ni conversión.", "SmartFood podría validar un flujo de retiro programado con los establecimientos interesados.")
        with tabs[3]:
            _single_rate_chart("Disposición a pagar anticipadamente", result["advance_payment"], "Pago anticipado favorable")
            render_interpretation(f"{_percent(result['advance_payment']['percent'])} de {result['advance_payment']['n']} respuestas válidas responden favorablemente.", "La disposición de pago puede depender del método, la confianza y las condiciones del servicio.", "Conviene priorizar medios de pago conocidos antes de ampliar opciones.")
        with tabs[4]:
            table = result["platform"]
            if table.empty:
                st.info("No hay respuestas válidas de plataforma.")
            else:
                figure = px.bar(table.sort_values("count"), x="count", y="plataforma_preferida", orientation="h", text="count", title="Plataforma preferida", labels={"count": "Respuestas", "plataforma_preferida": "Plataforma"})
                figure.update_layout(height=max(300, 50 * len(table)), margin=dict(l=10, r=20, t=55, b=30))
                render_plotly(figure)
                with st.expander("Ver datos detallados"):
                    st.dataframe(table, hide_index=True, use_container_width=True)
                top = table.sort_values("count", ascending=False).iloc[0]
                render_interpretation(f"La plataforma preferida es «{top['plataforma_preferida']}», con {int(top['count'])} respuestas.", "La preferencia muestra dónde sería más natural encontrar una futura función para el grupo filtrado.", "La integración con Mi ESPOL puede evaluarse como hipótesis de diseño, no como decisión ya validada.")
        with tabs[5]:
            table = result["features"]
            if table.empty:
                st.info("No hay funcionalidades válidas.")
            else:
                figure = px.bar(table.sort_values("count"), x="count", y="feature", orientation="h", text="count", title="Funcionalidades solicitadas", labels={"count": "Estudiantes", "feature": "Funcionalidad"})
                figure.update_layout(height=max(330, 50 * len(table)), margin=dict(l=10, r=20, t=55, b=30))
                render_plotly(figure)
                with st.expander("Ver datos detallados"):
                    st.dataframe(table, hide_index=True, use_container_width=True)
                top = table.sort_values("count", ascending=False).iloc[0]
                render_interpretation(f"La funcionalidad más mencionada es «{top['feature']}», con {int(top['count'])} estudiantes.", "La pregunta permite selección múltiple, por lo que una persona puede contar en más de una funcionalidad.", "SmartFood puede priorizar prototipos según frecuencia y validar después su utilidad real.", "La suma de porcentajes o conteos puede superar el total de estudiantes en preguntas múltiples.")
