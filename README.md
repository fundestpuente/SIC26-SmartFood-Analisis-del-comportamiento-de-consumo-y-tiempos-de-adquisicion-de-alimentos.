# SmartFood Analytics

Análisis descriptivo y exploratorio del consumo y de los tiempos de adquisición de alimentos entre estudiantes de ESPOL. Proyecto técnico del equipo Polytics, Samsung Innovation Campus 2026, aula EC-B.

Integrantes: Domenica Amores, José Santiago Checa Coello, Valeria de los Ángeles Gavela Corral, Adrian Pincay y Joshua Mero.

## Datos y límites

`data/raw/smartfood_encuesta.csv` contiene **datos reales** de 50 participantes, según confirmó el equipo (`origen_datos = Real`). La forma de recolección aún no ha sido verificada documentalmente. Por el tamaño y la selección de la muestra, los resultados no se generalizan a toda ESPOL. El contrato, el diccionario y el contexto preliminar de los establecimientos están en `docs/`. Puede reemplazarse por un CSV compatible desde el dashboard. Las categorías de establecimiento no identifican locales concretos.

## Instalación (Windows)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Ejecución

```powershell
python -m streamlit run dashboard/app.py
python -m pytest
```

`src/` contiene carga, validación, métricas y análisis independientes de Streamlit. `dashboard/` presenta filtros y gráficos. `tests/` contiene fixtures y verificaciones automatizadas. El desarrollo se organiza en PR dependientes: setup, procesamiento, consumo, adquisición, impacto e integración. Cada integrante debe revisar, modificar y validar su módulo antes de integrarlo.

El dashboard tiene cinco secciones: resumen, consumo, adquisición, impacto y tecnología. La barra lateral permite cargar otro CSV y filtrar por facultad, establecimiento, horario, presupuesto y tiempo disponible. «Restablecer filtros» vuelve a mostrar todos los registros. Si un CSV no cumple las reglas de `docs/data_contract.md`, se muestra el error sin presentar resultados parciales. Las pruebas de integración ejercitan la carga, la navegación, los filtros y el restablecimiento mediante el entorno de pruebas de Streamlit.

`data/derived/smartfood_establecimientos_estimados.csv` distribuye los 50 identificadores entre los ocho establecimientos del contexto usando la facultad como regla aproximada. Es un archivo derivado para aprendizaje: `establecimiento_especifico_estimado` no es una respuesta observada y no debe mezclarse con los porcentajes reales del CSV principal.

La futura plataforma de pedidos, pagos e integración institucional queda fuera de esta etapa. El índice de presión de tiempo es exploratorio; las asociaciones descriptivas no prueban causalidad.
