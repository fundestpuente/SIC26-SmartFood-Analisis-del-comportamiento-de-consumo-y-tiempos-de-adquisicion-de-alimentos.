# Validación del análisis de impacto

Sobre el dataset general **sintético** `data/raw/smartfood_encuesta.csv` procesado (50 registros), se verificaron los siguientes agregados descriptivos:

| Pregunta | Respuestas válidas (`n`) | Conteo favorable o afirmativo | Porcentaje |
|---|---:|---:|---:|
| Sustitución por snacks | 50 | 26 | 52 % |
| Omisión del almuerzo | 50 | 12 | 24 % |
| Retrasos | 50 | 13 | 26 % |
| Inasistencias | 50 | 3 | 6 % |
| Alguna afectación académica | 50 | 13 | 26 % |
| Pedido anticipado | 50 | 16 | 32 % |
| Pago anticipado | 50 | 14 | 28 % |
| Conocimiento de menús | 50 | 27 | 54 % |
| Consulta digital de menús | 50 | 12 | 24 % |

La unión de retrasos e inasistencias cuenta registros una sola vez. En este archivo, los 3 que indicaron inasistencia también indicaron retrasos; no se suman 13 + 3. Los tres cruces de tiempo (disponible/omisión, disponible/decisión ante fila y total/retrasos) contienen 50 pares válidos cada uno. Las pruebas comprueban además faltantes, valores no reconocidos, intervalos sin registros, denominadores por grupo y funcionalidades repetidas en una misma respuesta.

Para reproducir: `python -m pytest tests/test_impact.py` y `python -m pytest -q`. El archivo es sintético: sus cifras solo ilustran los cálculos, no son evidencia de comportamiento real, no prueban causalidad ni representan a los estudiantes de ESPOL.
