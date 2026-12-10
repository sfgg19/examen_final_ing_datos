---
name: polars-fechas-y-horas
description: Parse, format, extract components, filter, add/subtract durations (`pl.duration`, `dt.offset_by`), compute time differences (`dt.total_*`), and assign/convert timezones (`dt.replace_time_zone`, `dt.convert_time_zone`, `zoneinfo`) in Polars strictly as taught in `groupby.ipynb` ("Trabajando con Fechas y Horas"). Activate whenever working with Date, Time, Datetime, Duration, or timezone columns.
---

# Polars: Fechas, Horas, Duraciones y Zonas Horarias

**Notebook fuente:** `groupby.ipynb` (*Trabajando con Fechas y Horas*).  
**Restricción de examen:** Utilizar únicamente los métodos temporales, constructores y formatos documentados en esta skill.

---

## 1. Importación y Parseo de Datos Temporales

Polars soporta ISO 8601 (`AAAA-MM-DD HH:MM:SS` y `AAAA-MM-DDTHH:MM:SS`). Por defecto lee fechas como `String`.

- **En `read_csv`:**
  - Automático (ISO 8601): `pl.read_csv("archivo.csv", try_parse_dates=True)` (si falla, deja como `String`; precisión por defecto `[μs]`).
  - Explícito: `pl.read_csv("archivo.csv", schema_overrides={"clock_in": pl.Datetime})`.
- **En `read_json`:** **`read_json` NO soporta `try_parse_dates`** -> usar `schema_overrides`:
  ```python
  pl.read_json(
      "flights.json",
      schema_overrides={"departure_time": pl.Datetime, "arrival_time": pl.Datetime},
  )
  ```
- **En un `DataFrame` ya creado (ISO 8601):**
  ```python
  df.with_columns(pl.col("clock_in").str.to_datetime())
  ```
- **Formatos personalizados (sintaxis del crate `chrono` de Rust; incluir espacios exactos):**
  - Con `str.strptime(dtype=..., format=...)`:
    ```python
    df.with_columns(
        pl.col("us_format").str.strptime(dtype=pl.Datetime, format="%m/%d/%Y %I:%M %p"),
        pl.col("custom_format").str.strptime(dtype=pl.Datetime, format="%d-%b-%Y %H:%M"),
        pl.col("us_format").str.strptime(dtype=pl.Date, format="%m/%d/%Y %I:%M %p"),
        pl.col("us_format").str.strptime(dtype=pl.Time, format="%m/%d/%Y %I:%M %p"),
    )
    ```
  - Atajos equivalentes (`str.to_datetime`, `str.to_date`, `str.to_time`):
    ```python
    pl.col("us_format").str.to_datetime("%m/%d/%Y %I:%M %p")
    pl.col("us_format").str.to_date("%m/%d/%Y %I:%M %p")
    pl.col("us_format").str.to_time("%m/%d/%Y %I:%M %p")
    pl.col("order_date").str.to_date(format="%D")  # %D es atajo para %m/%d/%y
    ```
  *(Nota: aunque quieras solo `pl.Date` o `pl.Time`, `format` debe coincidir con toda la cadena original.)*

---

## 2. Conversión a Texto y Extracción de Componentes (`.dt`)

- **De `Datetime` a `Date` / `Time`:**
  - `pl.col("clock_in").dt.date()`
  - `pl.col("clock_in").dt.time()`
- **De temporal a cadena (`dt.to_string`):**
  - Sin formato -> ISO 8601: `pl.col("clock_in").dt.to_string()`
  - Con formato: `pl.col("clock_in").dt.to_string("%B %m, %Y")`, `pl.col("col").dt.to_string("%d/%m/%Y %H:%M")`.
- **Componentes de fecha/hora:**
  - `.dt.millennium()`, `.dt.century()`, `.dt.year()`, `.dt.month()`, `.dt.day()`, `.dt.quarter()`
  - `.dt.weekday()` (**1 = Lunes, 7 = Domingo**)
  - `.dt.days_in_month()`, `.dt.ordinal_day()` (día del año)
  - `.dt.is_business_day()` (`True` de lunes a viernes)
  - `.dt.is_leap_year()` (`True` si es año bisiesto)

---

## 3. Filtrado Temporal

- Usar `pl.date(...)`, `pl.time(...)`, `pl.datetime(...)` (expresiones; distintas de los tipos `pl.Date`, `pl.Time`, `pl.Datetime`) o `datetime.date` / `datetime.datetime` / `datetime.time` de Python.
- `df.filter(pl.col("date").dt.is_business_day())`
- `df.filter(pl.col("date") == pl.date(1803, 4, 30))`
- `df.filter(pl.col("date").is_between(pl.date(1800, 1, 1), pl.date(1899, 12, 31)))` (extremos inclusivos)
- `df.filter(pl.col("clock_in") >= pl.datetime(2025, 7, 1, 8, 53, 0))`

---

## 4. Sumar/Restar Tiempo y Tipo `Duration`

### Con `pl.duration(...)` (nativo de Polars) y `+` / `-`
- Unidades soportadas: `weeks`, `days`, `hours`, `minutes`, `seconds`, `milliseconds`, `microseconds`, `nanoseconds`.
  ```python
  history.with_columns((pl.col("date") + pl.duration(days=3)).alias("new_date"))
  ```
- **TRAMPA:** Polars conserva el tipo original de la columna. Si sumas `hours=5` a una columna `pl.Date`, las horas se ignoran. Convierte primero con `.cast(pl.Datetime)`:
  ```python
  pl.col("date").cast(pl.Datetime).add(pl.duration(weeks=8, days=3, hours=5))
  ```

### Con `dt.offset_by(...)` (recomendado para meses/años calendario)
- Respeta calendarios y años bisiestos (`mo` = mes calendario, `w` = semana, `d` = día, `h` = hora, `m` = minuto, `y` = año):
  ```python
  deliveries.with_columns(
      pl.col("order_date").dt.offset_by("-12h30m").alias("menos_12h30m"),
      pl.col("order_date").dt.offset_by("1mo").alias("mismo_dia_mes_siguiente"),
      pl.col("order_date").dt.offset_by("2w").alias("mas_2_semanas"),
  )
  ```

### Diferencias entre fechas (`Duration` y `dt.total_*`)
- Restar dos columnas `Date` o `Datetime` produce una columna `Duration` (ordenable de menor a mayor duración):
  ```python
  df = deliveries.with_columns(
      (pl.col("delivery_date") - pl.col("order_date")).alias("time_to_deliver")
  )
  df.with_columns(
      pl.col("time_to_deliver").dt.total_days().alias("total_days"),
      pl.col("time_to_deliver").dt.total_hours().alias("total_hours"),
      pl.col("time_to_deliver").dt.total_minutes().alias("total_minutes"),
  )
  ```

---

## 5. Zonas Horarias (`replace_time_zone`, `convert_time_zone`, `zoneinfo`)

- Por defecto, las fechas/horas son **naive** (sin zona horaria).
- Consultar zonas disponibles en biblioteca estándar:
  ```python
  import zoneinfo
  timezones = zoneinfo.available_timezones()
  "Europe/Paris" in timezones
  ```
- **`dt.replace_time_zone("Zona/Ciudad")` — ASIGNACIÓN (no conversión):**
  - Etiqueta una columna `pl.Datetime` naive con su zona horaria sin modificar la hora/minuto almacenados (pasa a `datetime[μs, Zona/Ciudad]`).
- **`dt.convert_time_zone("Otra/Zona")` — CONVERSIÓN:**
  - Convierte el instante ya etiquetado a la hora equivalente en otra zona horaria:
  ```python
  flights = flights.with_columns(
      pl.col("departure_time").dt.replace_time_zone("Europe/Paris")
  ).with_columns(
      pl.col("departure_time").dt.convert_time_zone("Asia/Tokyo").alias("hora_salida_tokio")
  )
  ```
