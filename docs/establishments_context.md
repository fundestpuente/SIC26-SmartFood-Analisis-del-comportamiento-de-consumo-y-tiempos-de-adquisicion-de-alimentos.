# Contexto preliminar de establecimientos

Para SmartFood se consideran ocho establecimientos principales dentro del campus Gustavo Galindo Velasco:

| Establecimiento | Observación inicial del equipo |
|---|---|
| Comedor CELEX | Alta afluencia y filas durante el almuerzo. |
| Fresh Food Lab | Alta afluencia y filas durante el almuerzo. |
| Date el Gusto UNI | Concentración de estudiantes por su oferta de comida rápida, combos y snacks. |
| Delifoodies | Recibe estudiantes, incluido prepolitécnico; la congestión observada sería menor que en CELEX. |
| Comedor FADCOM | Frecuentado principalmente por estudiantes de FADCOM. |
| FEPOL | Alternativa de comida rápida con afluencia moderada. |
| Naturíssimo | Alternativa disponible durante períodos amplios de la jornada. |
| Sweet & Coffee | Alternativa para estudiantes con poco tiempo o que desean evitar filas. |

El período de mayor congestión se estima entre las 11:30 y las 14:00, especialmente entre las 12:00 y las 14:00.

Estas observaciones son contexto inicial del equipo y deben contrastarse con los datos disponibles. No son conteos de la encuesta ni prueban que un establecimiento tenga mayor afluencia. El CSV actual registra categorías generales (`Comedor del campus`, `Bar o quiosco`, `Cafetería` y `Local de comida rápida`), por lo que el dashboard muestra los resultados de encuesta por categoría y presenta estos ocho lugares como contexto separado.

## Distribución estimada para aprendizaje

El archivo `data/derived/smartfood_establecimientos_estimados.csv` contiene una asignación aproximada de cada identificador a un establecimiento. La regla usa la facultad y alterna entre opciones cercanas definidas por el equipo; FADCOM se asigna a Comedor FADCOM. La columna `origen_asignacion` indica que la asignación es inferida y no corresponde a una respuesta registrada. Sus conteos sirven para probar el dashboard, no para afirmar afluencia real.
