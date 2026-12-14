# Guía Rápida (Defensa Oral) — JSON con JMESPath y Polars

## 1. Flujo general
`API GeoJSON (USGS)` → descarga y deserialización con `requests.json()` → filtro y proyección con `jmespath` → extracción de región con `re` → clasificación y resumen agrupado con `Polars` → exportación a CSV.

---

## 2. Qué hace internamente cada función

1. **`obtener_sismos(url: str) -> dict`**
   - Hace la petición HTTP GET con `requests.get(url, timeout=15)` y valida el estado HTTP con `raise_for_status()`.
   - Deserializa el JSON a un `dict` de Python con `respuesta.json()` (obligatorio porque `jmespath.search` no funciona sobre cadenas JSON crudas).

2. **`extraer_eventos(datos_crudos: dict) -> list[dict]`**
   - Ejecuta la expresión JMESPath:
     `features[?properties.mag >= `2.5`].{ubicacion: properties.place, magnitud: properties.mag}`
   - Filtra dentro de `features` solo eventos con magnitud `>= 2.5` (literal numérico entre backticks `` `2.5` ``).
   - Usa *multi-select hash* `{...}` para proyectar directamente una lista de diccionarios con llaves `ubicacion` y `magnitud`.
   - Devuelve `eventos or []` para asegurar que siempre retorne una lista aunque no haya coincidencias.

3. **`extraer_region(ubicacion: str) -> str`**
   - Aplica la regex precompilada `PATRON_REGION = re.compile(r",\s*([^,]+)$")`: busca una coma, espacios opcionales y captura en el grupo 1 todo lo que sigue hasta el final (`$`) que no contenga otra coma.
   - Si hay coincidencia (`coincidencia is not None`), retorna `coincidencia.group(1).strip()`.
   - Si el texto no tiene coma (ej. `"Fiji region"`), retorna `ubicacion.strip()`.

4. **`construir_resumen(eventos: list[dict]) -> pl.DataFrame`**
   - Construye `registros` por comprensión de lista descartando eventos con `ubicacion` o `magnitud` nulos y aplicando `extraer_region(...)`.
   - Crea un `pl.DataFrame` con esquema explícito (`pl.String` y `pl.Float64`) y aplica `.drop_nulls()`.
   - Añade la columna `severidad` con `pl.when().then().otherwise()` y literales `pl.lit("Leve")`, `pl.lit("Moderado")`, `pl.lit("Fuerte")`.
   - Agrupa por `"region"` con `group_by("region").agg(...)` calculando:
     - `pl.len().alias("cantidad_eventos")`: total de sismos por región.
     - `pl.col("magnitud").max().alias("magnitud_maxima")`: mayor magnitud.
     - `pl.col("magnitud").mean().round(2).alias("magnitud_promedio")`: promedio redondeado a 2 decimales.
     - `pl.col("magnitud").filter(pl.col("severidad") == "Fuerte").len().alias("cantidad_fuertes")`: agregación condicional dentro del grupo.
   - Ordena por `["magnitud_maxima", "cantidad_eventos"]` ambos descendentes.

5. **`guardar_csv(df: pl.DataFrame, ruta_salida: Path) -> None`**
   - Crea los directorios padre si no existen y escribe el CSV con `df.write_csv(ruta_salida)`.

6. **`main() -> None`**
   - Coordina el pipeline completo e imprime la tabla resumen y la cantidad de filas guardadas.

---

## 3. Casos borde y supuestos (clave para defender al docente)
- **Ubicaciones sin coma:** registros como `"Fiji region"` o `"Mid-Indian Ridge"` no fallan porque `extraer_region` devuelve el texto limpio cuando `re.search` retorna `None`.
- **Umbrales de severidad explicitados:** como el enunciado no dio cortes numéricos, se fijaron explícitamente en `PLAN.md` (`< 4.0` Leve, `4.0–4.99` Moderado, `>= 5.0` Fuerte).
- **Regla de JMESPath:** pasar `dict` (no `str`) y encerrar números entre backticks `` `2.5` ``.
