# SmartFood Analytics

Análisis descriptivo y exploratorio del consumo y de los tiempos de adquisición de alimentos entre estudiantes de ESPOL. Proyecto técnico del equipo Polytics, Samsung Innovation Campus 2026, aula EC-B.

Integrantes: Domenica Amores, José Santiago Checa Coello, Valeria de los Ángeles Gavela Corral, Adrian Pincay y Joshua Mero.

## Datos y límites

`data/raw/smartfood_datos_sinteticos.csv` fue proporcionado como archivo **sintético** de 50 filas. Sus resultados sirven para probar la herramienta, no describen respuestas reales ni permiten generalizar a la población estudiantil. El contrato y el diccionario están en `docs/`. Puede reemplazarse por un CSV compatible desde el dashboard. Las categorías de establecimiento no identifican locales concretos.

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

La futura plataforma de pedidos, pagos e integración institucional queda fuera de esta etapa. El índice de presión de tiempo es exploratorio; las asociaciones descriptivas no prueban causalidad.
