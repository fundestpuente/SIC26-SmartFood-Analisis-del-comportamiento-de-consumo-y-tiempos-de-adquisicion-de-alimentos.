# Contrato de datos

Una fila representa un estudiante anónimo. El CSV se lee en UTF-8. Son obligatorias `id_estudiante` y `facultad`; las demás columnas del diccionario son opcionales y sus análisis se omiten si faltan. Los identificadores no deben repetirse y `facultad` debe ser una de FIEC, FIMCP, FICT, FCNM, FCSH, FADCOM, FIMCM o FCV.

Los tiempos están en minutos y el presupuesto en USD. Los números negativos, días de compra superiores a días de asistencia, satisfacción fuera de 1–5 y horarios ajenos a HH:MM se reportan como errores. Los campos vacíos se conservan como valores ausentes; cero es un valor distinto. Los booleanos aceptan Sí/No, si/no, true/false y 1/0. Las selecciones múltiples usan punto y coma. El preprocesamiento devuelve una copia y no elimina valores atípicos.

`load_dataset(path)` devuelve un DataFrame; `validate_schema(df)` devuelve una lista de errores; `preprocess_data(df)` convierte los tipos y devuelve una copia; `generate_quality_report(df)` devuelve un diccionario. Los análisis reciben el DataFrame procesado y devuelven diccionarios o tablas. Las cifras son descriptivas y usan como denominador las respuestas válidas de cada variable.

El índice de presión de tiempo, propuesto aquí con fin exploratorio, es 100 × (desplazamiento + fila + entrega) / tiempo disponible. Se omite con componentes ausentes o tiempo disponible no positivo. El tiempo restante puede ser negativo.
