"""Acquisition-time analyses with one interpretable analysis per tab."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src.analysis.acquisition import METHODOLOGICAL_NOTES, classify_peak_lunch_window, summarize_acquisition_variables
from src.metrics import calculate_acquisition_time, calculate_remaining_time, calculate_time_pressure_index
from dashboard.components.ui import add_mean_median_lines, establishment_column, get_theme, render_interpretation, render_kpi_row, render_plotly, style_boxplot
from dashboard.styles.theme import establishment_color


def should_render_heatmap(df: pd.DataFrame, row_col: str = "franja_almuerzo", col_col: str = "establecimiento_frecuente", min_records_per_cell: int = 3) -> tuple[bool, pd.DataFrame]:
    """Keep the legacy diagnostic guard available for tests and callers."""
    if df.empty or row_col not in df.columns or col_col not in df.columns:
        return False, pd.DataFrame()
    valid = df.dropna(subset=[row_col, col_col])
    if valid.empty:
        return False, pd.DataFrame()
    counts = pd.crosstab(valid[row_col], valid[col_col])
    if counts.empty or (counts.values < min_records_per_cell).any():
        return False, counts
    return True, counts


def _boxplot(df: pd.DataFrame, x: str, y: str, title: str, x_label: str, color_column: str | None = None, color_map: dict[str, str] | None = None) -> go.Figure:
    figure = px.box(df, x=x, y=y, color=color_column, color_discrete_map=color_map, points="suspectedoutliers", labels={x: x_label, y: "Minutos"}, title=title)
    style_boxplot(figure)
    figure.update_yaxes(title_text="Minutos (min)")
    figure.update_layout(height=405, margin=dict(l=10, r=20, t=55, b=55))
    return figure


def _histogram(values: pd.Series, title: str, x_label: str) -> go.Figure:
    figure = px.histogram(values.to_frame("valor"), x="valor", nbins=10, labels={"valor": x_label, "count": "Respuestas"}, title=title)
    figure.update_traces(hovertemplate="Rango: %{x}<br>Respuestas: %{y}<extra></extra>")
    add_mean_median_lines(figure, values)
    figure.update_xaxes(title_text=x_label, ticksuffix=" min")
    figure.update_yaxes(title_text="Respuestas")
    figure.update_layout(height=340, bargap=0.08, margin=dict(l=10, r=20, t=55, b=30))
    return figure


def _time_buckets(series: pd.Series) -> pd.Series:
    parsed = pd.to_datetime(series.astype("string"), format="%H:%M", errors="coerce")
    minutes = parsed.dt.hour * 60 + parsed.dt.minute
    bucket = (minutes // 30) * 30
    return bucket.map(lambda value: pd.NA if pd.isna(value) else f"{int(value // 60):02d}:{int(value % 60):02d}").astype("string")


def _heatmap_data(df: pd.DataFrame, establishment_col: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    required = {"hora_almuerzo", establishment_col, "tiempo_fila_min"}
    if not required <= set(df.columns):
        return pd.DataFrame(), pd.DataFrame()
    valid = df[list(required)].copy()
    valid["tiempo_fila_min"] = pd.to_numeric(valid["tiempo_fila_min"], errors="coerce")
    valid["horario"] = _time_buckets(valid["hora_almuerzo"])
    valid = valid.dropna(subset=["horario", establishment_col, "tiempo_fila_min"])
    if valid.empty:
        return pd.DataFrame(), pd.DataFrame()
    summary = valid.groupby([establishment_col, "horario"], observed=True)["tiempo_fila_min"].agg(mediana="median", n="size").reset_index()
    median = summary.pivot(index=establishment_col, columns="horario", values="mediana")
    counts = summary.pivot(index=establishment_col, columns="horario", values="n").fillna(0)
    return median, counts


def _valid_series(df: pd.DataFrame, column: str) -> pd.Series:
    return pd.to_numeric(df.get(column, pd.Series(dtype=float)), errors="coerce").dropna()


def render_acquisition_dashboard(df: pd.DataFrame, col_hora: str = "hora_almuerzo", col_establecimiento: str = "establecimiento_frecuente", col_fila: str = "tiempo_fila_min", col_max_aceptable: str = "tiempo_maximo_aceptable_min", min_cell_heatmap: int = 3) -> None:
    st.subheader("Tiempos de adquisición")
    st.caption(f"Muestra activa: n={len(df)}. {METHODOLOGICAL_NOTES['alcance']}")
    if df.empty:
        st.info("No hay registros disponibles para visualizar los tiempos de adquisición.")
        return
    active_establishment = establishment_column(df)
    working = df.copy()
    if col_hora not in working.columns and "hora_adquisicion" in working.columns:
        col_hora = "hora_adquisicion"
    if col_establecimiento not in working.columns and "establecimiento" in working.columns:
        col_establecimiento = "establecimiento"
    if active_establishment in working.columns:
        col_establecimiento = active_establishment
    if col_max_aceptable not in working.columns and "espera_maxima_aceptable_min" in working.columns:
        col_max_aceptable = "espera_maxima_aceptable_min"

    total = calculate_acquisition_time(working)
    pressure = calculate_time_pressure_index(working).dropna()
    remaining = calculate_remaining_time(working).dropna()
    summary = summarize_acquisition_variables(working).set_index("variable")
    render_kpi_row([
        {"label": "Espera media", "value": f"{summary.loc['fila', 'media']:.1f} min" if summary.loc['fila', 'n'] else "Sin datos", "help": "Tiempo medio de espera en fila antes de realizar o recibir el pedido."},
        {"label": "Tiempo total medio", "value": f"{summary.loc['total', 'media']:.1f} min" if summary.loc['total', 'n'] else "Sin datos", "help": "Media de la suma desplazamiento + fila + entrega en respuestas completas."},
        {"label": "Tiempo disponible medio", "value": f"{summary.loc['disponible', 'media']:.1f} min" if summary.loc['disponible', 'n'] else "Sin datos", "help": "Ventana media declarada entre una clase y la siguiente."},
        {"label": "IPT medio", "value": f"{pressure.mean():.1f}%" if not pressure.empty else "Sin datos", "help": "Índice de Presión de Tiempo exploratorio: 100 × (desplazamiento + fila + entrega) / tiempo disponible. Valores > 100 % indican déficit frente al margen disponible."},
    ], columns=4)
    st.caption("En cajas: rango intercuartílico, mediana, media y valores atípicos se distinguen con el estilo común del dashboard.")

    with st.container(border=True):
        st.subheader("Análisis de tiempos de adquisición")
        tabs = st.tabs(["Distribución de espera", "Por establecimiento", "Perfil temporal", "Comparación por horario", "Tiempo total", "Presión de tiempo", "Tiempo restante", "Espera vs máximo", "Cruce de horarios"])
        with tabs[0]:
            values = _valid_series(working, col_fila)
            if values.empty:
                st.info("No hay tiempos de espera válidos.")
            else:
                render_plotly(_histogram(values, "Distribución del tiempo en fila", "Espera en fila (min)"))
                render_interpretation(f"La espera media es {values.mean():.1f} minutos y la mediana es {values.median():.1f} minutos en {len(values)} respuestas.", "La diferencia entre ambos estadísticos ayuda a identificar asimetrías y esperas particularmente largas.", "Esta referencia puede alimentar alertas de fila y comparaciones entre locales.")
        with tabs[1]:
            valid = working[[col_establecimiento, col_fila]].copy() if {col_establecimiento, col_fila} <= set(working.columns) else pd.DataFrame()
            if valid.empty:
                st.info("No hay datos suficientes para comparar establecimientos.")
            else:
                valid[col_fila] = pd.to_numeric(valid[col_fila], errors="coerce")
                valid = valid.dropna()
                valid["grupo_n"] = valid[col_establecimiento].map(valid[col_establecimiento].value_counts().map(lambda n: f"(n={n})"))
                valid["grupo_label"] = valid[col_establecimiento].astype(str) + " " + valid["grupo_n"]
                color_map = {str(value): establishment_color(value) for value in valid[col_establecimiento].dropna().unique()}
                render_plotly(_boxplot(valid, "grupo_label", col_fila, "Espera por establecimiento", "Establecimiento", color_column=col_establecimiento, color_map=color_map))
                medians = valid.groupby(col_establecimiento)[col_fila].median().sort_values(ascending=False)
                top_name, top_value = medians.index[0], medians.iloc[0]
                render_interpretation(f"La mediana más alta corresponde a «{top_name}», con {top_value:.1f} minutos.", "Las cajas muestran variabilidad, mediana, media y observaciones atípicas; los grupos incluyen su tamaño n.", "La comparación puede orientar qué locales conviene observar primero en una futura medición operativa.", "Los grupos pequeños producen estimaciones menos estables y no permiten afirmar causalidad.")
        with tabs[2]:
            if col_hora not in working or col_fila not in working:
                st.info("Faltan columnas de horario o espera.")
            else:
                profile_df = working[[col_hora, col_fila]].copy()
                profile_df["franja"] = classify_peak_lunch_window(profile_df, col_hora=col_hora)
                profile_df[col_fila] = pd.to_numeric(profile_df[col_fila], errors="coerce")
                profile_df = profile_df.dropna(subset=["franja", col_fila])
                if profile_df.empty:
                    st.info("No hay grupos horarios válidos.")
                else:
                    render_plotly(_boxplot(profile_df, "franja", col_fila, "Espera dentro y fuera de 11:30–14:00", "Franja"))
                    med = profile_df.groupby("franja")[col_fila].median()
                    inside = float(med.get("Dentro de 11:30-14:00", float("nan")))
                    outside = float(med.get("Fuera de 11:30-14:00", float("nan")))
                    render_interpretation(f"La mediana es {inside:.1f} min dentro del pico y {outside:.1f} min fuera del pico." if pd.notna(inside) and pd.notna(outside) else "La gráfica muestra los grupos horarios con respuestas válidas.", "La comparación es descriptiva del conjunto filtrado y no demuestra que el horario cause una espera mayor.", "El perfil puede orientar la programación de mediciones y avisos de disponibilidad.", "La etiqueta de pico representa una hipótesis operativa para 11:30–14:00.")
        with tabs[3]:
            if col_hora not in working or col_fila not in working:
                st.info("Faltan columnas para comparar horarios.")
            else:
                by_hour = working[[col_hora, col_fila]].copy()
                by_hour["intervalo"] = _time_buckets(by_hour[col_hora])
                by_hour[col_fila] = pd.to_numeric(by_hour[col_fila], errors="coerce")
                by_hour = by_hour.dropna()
                if by_hour.empty:
                    st.info("No hay intervalos horarios válidos.")
                else:
                    medians = by_hour.groupby("intervalo")[col_fila].median().reset_index(name="mediana")
                    medians["intervalo"] = pd.Categorical(medians["intervalo"], sorted(medians["intervalo"]))
                    figure = px.line(medians, x="intervalo", y="mediana", markers=True, labels={"intervalo": "Intervalo", "mediana": "Mediana de espera (min)"}, title="Mediana de espera por intervalo de 30 minutos")
                    render_plotly(figure)
                    peak = medians.loc[medians["mediana"].idxmax()]
                    render_interpretation(f"El intervalo con mayor mediana de espera es {peak['intervalo']}, con {peak['mediana']:.1f} minutos.", "Los intervalos se agrupan cada 30 minutos para evitar una fragmentación excesiva con una muestra pequeña.", "El resultado puede ayudar a priorizar qué franjas requieren información actualizada.", "No todas las franjas tienen necesariamente el mismo número de respuestas.")
        with tabs[4]:
            values = total.dropna()
            if values.empty:
                st.info("No hay tiempos totales válidos.")
            else:
                render_plotly(_histogram(values, "Distribución del tiempo total de adquisición", "Tiempo total (min)"))
                render_interpretation(f"El tiempo total medio es {values.mean():.1f} minutos y la mediana es {values.median():.1f} minutos ({len(values)} respuestas).", "El tiempo total combina los componentes disponibles en el registro y representa una parte del descanso entre clases.", "Mostrar el tiempo total estimado puede ayudar a comparar alternativas antes de desplazarse.")
        with tabs[5]:
            if pressure.empty:
                st.info("No hay pares válidos de tiempo total y tiempo disponible.")
            else:
                figure = px.histogram(pressure.to_frame("ipt"), x="ipt", nbins=10, labels={"ipt": "Índice de presión de tiempo (%)", "count": "Respuestas"}, title="Índice de presión de tiempo")
                figure.update_traces(hovertemplate="IPT: %{x}<br>Respuestas: %{y}<extra></extra>")
                add_mean_median_lines(figure, pressure)
                figure.add_vline(x=100, line_color=get_theme().danger, line_dash="dash", annotation_text="100% disponible", annotation_position="top left")
                figure.update_xaxes(ticksuffix=" %")
                figure.update_yaxes(title_text="Respuestas")
                figure.update_layout(height=360, bargap=0.08, margin=dict(l=10, r=20, t=55, b=30))
                render_plotly(figure)
                over = int((pressure > 100).sum())
                render_interpretation(f"{over} de {len(pressure)} respuestas válidas superan el 100% del tiempo disponible ({over / len(pressure) * 100:.1f}%).", "Un índice superior a 100% indica que el tiempo calculado de adquisición excede el tiempo disponible declarado.", "SmartFood podría priorizar avisos de alternativas rápidas cuando el índice sugiera presión elevada.", "El índice depende de las columnas disponibles y de respuestas declaradas; no mide retrasos observados directamente.")
        with tabs[6]:
            if remaining.empty:
                st.info("No hay tiempos restantes válidos.")
            else:
                render_plotly(_histogram(remaining, "Distribución del tiempo restante", "Tiempo restante (min)"))
                negative = int((remaining < 0).sum())
                render_interpretation(f"El tiempo restante medio es {remaining.mean():.1f} minutos; {negative} de {len(remaining)} respuestas tienen un valor negativo." if negative else f"El tiempo restante medio es {remaining.mean():.1f} minutos y no hay valores negativos en {len(remaining)} respuestas.", "Un valor negativo representa un déficit frente al tiempo disponible declarado, no un dato inválido por sí mismo.", "Esta señal puede apoyar recomendaciones de compra rápida o retiro programado.")
        with tabs[7]:
            habitual = _valid_series(working, col_fila)
            maximum = _valid_series(working, col_max_aceptable)
            pair = pd.concat([habitual.rename("Habitual"), maximum.rename("Máximo aceptable")], axis=1).dropna()
            if pair.empty:
                st.info("No hay pares válidos de espera habitual y máximo aceptable.")
            else:
                table = pair.median().rename_axis("Indicador").reset_index(name="Mediana")
                figure = px.bar(table, x="Indicador", y="Mediana", text_auto=".1f", labels={"Mediana": "Minutos"}, title="Espera habitual frente al máximo aceptable")
                max_med = max(float(table["Mediana"].max()) * 1.18, 10.0)
                figure.update_traces(textposition="outside", hovertemplate="%{x}: %{y:.1f} min<extra></extra>")
                figure.update_yaxes(ticksuffix=" min", range=[0, max_med])
                figure.update_layout(height=360, margin=dict(l=10, r=20, t=55, b=30))
                render_plotly(figure)
                render_interpretation(f"La mediana de espera habitual es {pair['Habitual'].median():.1f} min frente a {pair['Máximo aceptable'].median():.1f} min como máximo aceptable ({len(pair)} pares).", "La brecha resume tolerancia declarada y experiencia reportada en las mismas respuestas válidas.", "La diferencia puede orientar umbrales de aviso, sin asumir que un umbral garantice satisfacción.")
        with tabs[8]:
            median, counts = _heatmap_data(working, col_establecimiento)
            if median.empty:
                st.info("No hay suficientes columnas válidas para construir el cruce horario.")
            else:
                enough_cells = int((counts >= min_cell_heatmap).sum().sum())
                if enough_cells >= 4:
                    figure = px.imshow(median, text_auto=".1f", labels={"x": "Intervalo horario", "y": "Establecimiento", "color": "Mediana de espera (min)"}, title="Mediana de espera por intervalo horario y establecimiento", color_continuous_scale=list(get_theme().heatmap))
                    render_plotly(figure)
                    cells = int((counts >= min_cell_heatmap).sum().sum())
                    render_interpretation(f"Se muestran {cells} combinaciones con al menos {min_cell_heatmap} respuestas; las demás quedan sin color por falta de información.", "El color representa la mediana de espera por establecimiento e intervalo de 30 minutos.", "El cruce puede orientar dónde y cuándo validar la disponibilidad de SmartFood.", "Las celdas con menos respuestas no se rellenan ni se interpretan como cero.")
                else:
                    figure = px.imshow(counts.astype(int), text_auto=True, labels={"x": "Intervalo horario", "y": "Establecimiento", "color": "Respuestas"}, title="Frecuencia observada por horario y establecimiento", color_continuous_scale=list(get_theme().heatmap))
                    render_plotly(figure)
                    render_interpretation(f"Solo {enough_cells} celdas alcanzan el mínimo de {min_cell_heatmap} respuestas; se muestra la frecuencia observada para no inventar medianas.", "La visualización identifica dónde hay registros, pero no permite comparar tiempos con estabilidad suficiente.", "Estos vacíos pueden orientar una futura recolección de datos antes de habilitar comparaciones operativas.", "La omisión original se producía porque la validación exigía que todas las celdas, incluidos ceros, tuvieran al menos tres registros.")


def render(df: pd.DataFrame) -> None:
    render_acquisition_dashboard(df)
