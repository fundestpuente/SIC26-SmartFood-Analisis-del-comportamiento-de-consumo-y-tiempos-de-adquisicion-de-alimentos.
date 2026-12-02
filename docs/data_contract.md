# Contrato de datos

Una fila representa un estudiante anónimo. El CSV se lee en UTF-8. Son obligatorias `id_estudiante` y `facultad`; las demás columnas del diccionario son opcionales y sus análisis se omiten si faltan. Los identificadores no deben repetirse y `facultad` debe ser una de FIEC, FIMCP, FICT, FCNM, FCSH, FADCOM, FIMCM o FCV.

El archivo predeterminado contiene **datos reales**, según confirmó el equipo; `origen_datos` indica «Real». La forma de recolección aún no ha sido verificada documentalmente. Al cargar otro archivo, la procedencia debe declararse según su propia fuente, sin atribuirle automáticamente este origen.

Los tiempos están en minutos y el presupuesto en USD. Los números negativos, días de compra superiores a días de asistencia, satisfacción fuera de 1–5 y horarios ajenos a HH:MM se reportan como errores. Los campos vacíos se conservan como valores ausentes; cero es un valor distinto. Los booleanos aceptan Sí/No, si/no, true/false y 1/0. Las selecciones múltiples usan punto y coma. El preprocesamiento devuelve una copia y no elimina valores atípicos.

`load_dataset(path)` devuelve un DataFrame; `validate_schema(df)` devuelve una lista de errores; `preprocess_data(df)` convierte los tipos y devuelve una copia; `generate_quality_report(df)` devuelve un diccionario. Los análisis reciben el DataFrame procesado y devuelven diccionarios o tablas. Las cifras son descriptivas y usan como denominador las respuestas válidas de cada variable.

El índice de presión de tiempo, propuesto aquí con fin exploratorio, es 100 × (desplazamiento + fila + entrega) / tiempo disponible. Se omite con componentes ausentes o tiempo disponible no positivo. El tiempo restante puede ser negativo.

## Indicadores de impacto

`analyze_food_behavior` cuenta sustitución por snacks y omisión del almuerzo cuando la frecuencia declarada es «A veces», «Frecuentemente» o «Siempre». `analyze_academic_impact` cuenta retrasos e inasistencias afirmativas y su unión por estudiante sin duplicarlo. Para la unión, un «sí» en cualquiera de las preguntas es suficiente; un «no» solo es concluyente si se respondieron ambas. Por ello, el `n` de la unión puede diferir de los `n` individuales. Los porcentajes se calculan sobre respuestas reconocidas y válidas de cada pregunta, nunca sobre todas las filas; si no hay ninguna, el porcentaje es `NaN` y el dashboard indica «Sin datos».

En `analyze_technology_acceptance`, pedido anticipado favorable significa «Probablemente sí» o «Definitivamente sí», y pago anticipado favorable significa «Sí». Son medidas de **disposición declarada**, no de uso efectivo. Conocimiento y consulta de menús se calculan por separado. Las funcionalidades delimitadas por `;` se cuentan una vez por estudiante y funcionalidad, incluso si se repiten en su respuesta; sus conteos no deben sumarse como si fueran preguntas excluyentes.

`analyze_impact_cross_tabs` compara tiempo disponible con omisión y decisión ante la fila, y tiempo total de adquisición (desplazamiento + fila + entrega, si están los tres) con retrasos. Usa intervalos fijos de minutos `0–15`, `>15–30`, `>30–60`, `>60`; valores ausentes o negativos se excluyen. Cada fila informa `count`, `n` de pares válidos en ese intervalo y `percent = 100 × count / n`. Los intervalos sin pares tienen `n=0` y porcentaje `NaN`, o la tabla queda vacía si no hay pares en ningún intervalo. Son asociaciones descriptivas: no permiten atribuir causas ni generalizar a toda ESPOL.
