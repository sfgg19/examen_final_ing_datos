# Guía Rápida (Defensa Oral) — Web Scraping con BeautifulSoup y Polars

## 1. Flujo general
`URL (HTML)` → descarga con `requests` → árbol DOM con `BeautifulSoup` → extracción a `list[dict]` → limpieza, conversión de tipos y agrupación con `Polars` → exportación a CSV.

---

## 2. Qué hace internamente cada función

1. **`obtener_html(url: str) -> str`**
   - Envía una petición HTTP GET con `requests.get(url, timeout=15)`.
   - Valida que el servidor haya respondido con éxito (`raise_for_status()`).
   - Retorna el texto HTML crudo (`respuesta.text`).

2. **`parsear_html(html: str) -> BeautifulSoup`**
   - Construye el árbol de etiquetas HTML usando `BeautifulSoup(html, "html.parser")` (parser nativo de Python enseñado en clase).

3. **`extraer_autos(sopa: BeautifulSoup) -> list[dict]`**
   - Busca todos los contenedores `<div class="car_block">` con `sopa.find_all(...)`.
   - Para cada bloque, localiza internamente los `<span>` con clases `car_name`, `mpg` y `from`.
   - Si falta alguna etiqueta (`is None`), omite ese bloque para evitar errores en tiempo de ejecución.
   - De `mpg` (ej. `"18.0 mpg"` o `"- mpg"`) toma el primer token antes del espacio (`split(" ")[0]`).
   - De `from` (ej. `"(1970, USA)"`) quita los paréntesis con `.strip("()")` y separa año y región con `.split(", ")`.
   - Guarda cada registro como diccionario dentro de la lista `autos`.

4. **`construir_resumen(autos: list[dict]) -> pl.DataFrame`**
   - Convierte `autos` en un `pl.DataFrame`.
   - En `with_columns`, convierte `mpg` a `pl.Float64` y `anio` a `pl.Int64` usando `strict=False`: así, los valores sucios como `"-"` se convierten en `null` en lugar de romper el programa.
   - Aplica `.drop_nulls(...)` para eliminar los registros incompletos (los 8 autos sin `mpg` numérico).
   - Agrupa por `"region"` con `group_by("region").agg(...)` calculando en paralelo:
     - `pl.len().alias("cantidad_modelos")`: cantidad de vehículos por región.
     - `pl.col("mpg").mean().round(2).alias("mpg_promedio")`: promedio redondeado a 2 decimales.
     - `pl.col("nombre").sort_by("mpg", descending=True).first().alias("mejor_modelo")`: ordena los nombres dentro de cada grupo según su `mpg` descendente y toma el primero.
   - Ordena el resultado final por `mpg_promedio` descendente.

5. **`guardar_csv(df: pl.DataFrame, ruta_salida: Path) -> None`**
   - Crea las carpetas padre si no existen (`mkdir(parents=True, exist_ok=True)`) y exporta con `df.write_csv(ruta_salida)`.

6. **`main() -> None`**
   - Orquesta las 5 funciones en orden top-down e imprime el DataFrame final y la cantidad de filas guardadas (`resumen.height`).

---

## 3. Casos borde manejados (clave para defender al docente)
- **Paréntesis en `span.from`:** en el HTML real aparece `(1970, USA)`, por eso se limpia con `.strip("()")` antes de dividir por coma.
- **Valores no numéricos en `span.mpg`:** 8 autos tienen `"- mpg"`. Con `cast(pl.Float64, strict=False)` + `drop_nulls()` se descartan de forma controlada y quedan 398 registros válidos.
- **Etiquetas faltantes:** verificación explícita `if etiqueta is None: continue`.
