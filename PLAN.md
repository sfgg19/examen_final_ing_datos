1. Objetivo

[Describir en 1 o 2 oraciones que fuente de datos se usa, que procesamiento
o modelo se aplica y cual es la salida final esperada.]


2. Requerimientos

- [Paso 1 en lenguaje natural, sin mencionar librerias ni tecnologias.]
- [Paso 2 en lenguaje natural.]
- [Paso 3 en lenguaje natural.]
- [Paso 4 en lenguaje natural.]


3. Entradas

URL o archivo:
[URL o ruta local en data/raw/...]

Formato:
[HTML / JSON / CSV / tabla numerica]

Campos relevantes:
- [Campo o etiqueta 1]
- [Campo o etiqueta 2]


4. Salida esperada

Archivo o reporte:
[Ruta data/processed/resultado.csv o reporte en consola]

Columnas o metricas:
- [columna_1 (tipo)]
- [columna_2 (tipo)]

Orden y reglas:
[Criterio de ordenamiento, agrupacion y manejo de nulos]


5. Plan de implementacion

1. obtener_datos(fuente: str) -> str
2. extraer_registros(datos: str) -> list[dict]
3. construir_resumen(registros: list[dict]) -> pl.DataFrame
4. guardar_csv(df: pl.DataFrame, ruta_salida: Path) -> None
5. main() -> None
