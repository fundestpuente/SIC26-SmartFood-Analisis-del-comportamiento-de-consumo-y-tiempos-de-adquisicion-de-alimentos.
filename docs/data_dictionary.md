# Diccionario del CSV de prueba

Fuente: archivo `smartfood_encuesta.csv` proporcionado por el equipo y confirmado por este como datos reales. Contiene 50 registros, 27 columnas, 50 identificadores distintos y ningún campo vacío en la versión inspeccionada. El método exacto de recolección no está verificado; por tamaño y selección de muestra no permite inferencias sobre toda ESPOL. La columna `origen_datos` del archivo recibido decía «Sintético» y fue corregida a «Real» tras la confirmación del equipo el 1 de diciembre de 2026.

| Columnas | Tipo procesado | Significado |
|---|---|---|
| id_estudiante | texto | Identificador anónimo |
| facultad, establecimiento_frecuente, decision_ante_fila, metodo_pago, plataforma_preferida, origen_datos | texto | Categorías de respuesta |
| semestre, dias_asistencia, dias_compra_alimentos, satisfaccion_actual | número | Semestre, días semanales y escala 1–5 |
| presupuesto_usd | número | Presupuesto en USD |
| tiempo_disponible_min, tiempo_desplazamiento_min, tiempo_fila_min, tiempo_entrega_min, tiempo_maximo_aceptable_min | número | Minutos |
| hora_almuerzo | texto HH:MM | Hora habitual |
| retraso_clases, falta_clases, conoce_menus_mi_espol, consulta_menus_digitales | booleano nullable | Respuesta sí/no |
| frecuencia_sustitucion_snacks, frecuencia_omision_almuerzo, usaria_pedido_anticipado, acepta_pago_anticipado | texto | Frecuencia o disposición declarada |
| funcionalidades_preferidas | texto separado por ; | Respuesta múltiple |

Los establecimientos del archivo son categorías genéricas: Comedor del campus, Local de comida rápida, Bar o quiosco y Cafetería. No equivalen a establecimientos concretos verificados.
