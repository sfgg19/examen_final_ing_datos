---
name: polars-filter
description: Filter and partition Polars DataFrames using `filter`, `remove`, relational/logical operators, `is_in`, `is_between`, `.str` and `.dt` predicates, null-safe predicates (`is_null`, `is_not_null`, `eq_missing`, `ne_missing`), uniqueness predicates (`is_unique`, `is_duplicated`, `is_first_distinct`, `is_last_distinct`), conditional `pl.when().then().otherwise()`, and `partition_by` strictly as taught in `filter.ipynb`. Activate whenever filtering rows, writing conditionals, or splitting DataFrames by group keys.
---

# Polars: Filtrado (`filter`), Condicionales (`when/then`) y Particionado (`filter.ipynb`)

**Notebook fuente:** `filter.ipynb`.  
**Restricción de examen:** Utilizar únicamente los operadores, predicados y métodos documentados en esta skill.

---

## 1. Fundamentos de `filter` y `remove`

- `df.filter(expr)` conserva filas donde `expr` evalúa a `True` (equivalente a `WHERE` en SQL). La expresión **debe ser booleana** (otro tipo produce error).
- `df.remove(expr)` realiza la lógica inversa: **excluye** filas donde `expr` es `True`.
- **Operadores relacionales (y métodos equivalentes):** `==` (`eq`), `!=` (`ne`), `<` (`lt`), `<=` (`le`), `>` (`gt`), `>=` (`ge`).
- **Operadores lógicos (NUNCA usar `and`, `or`, `not` de Python):**
  - `&` (AND — tiene mayor precedencia que `|`; envolver siempre cada condición en paréntesis).
  - `|` (OR).
  - `^` (XOR / OR exclusivo: verdadero solo si se cumple **exactamente una** de las dos condiciones; equivalente `.xor()`).
  - `~` (NOT / negación).
- **Columnas booleanas directas:** `df.filter(pl.col("iced"))` y `df.filter(~pl.col("iced"))`.

---

## 2. Predicados de Pertenencia, Rangos y Texto

- **Pertenencia (`is_in`):**
  ```python
  coffees.filter(pl.col("size").is_in(["M", "L"]))
  ```
- **Rangos (`is_between`):** incluye ambos extremos por defecto (`closed="both"`; otras opciones: `"left"`, `"right"`, `"none"`):
  ```python
  coffees.filter(pl.col("price").is_between(3, 5))
  ```
- **Texto (`.str`):**
  ```python
  coffees.filter(pl.col("coffee_name").str.starts_with("C"))
  coffees.filter(pl.col("coffee_name").str.contains("(?i)latte|brew"))  # soporta regex
  ```

---

## 3. Filtrado con Fechas y Horas

- Al leer un CSV con `try_parse_dates=True`, los `Datetime` sin zona horaria son **naive** (sin zona asumida).
- **TRAMPA CRÍTICA:** Polars **NO** permite comparar una columna `Date`/`Datetime` contra un `str` (`pl.col("time_of_purchase") >= "2025-06-01"` lanza `InvalidOperationError`).
- Usar objetos de `datetime` de Python o constructores de Polars (`pl.date` / `pl.datetime` — nota: `pl.date` es función/expresión, distinto al tipo `pl.Date`):
  ```python
  import datetime as dt

  coffees.filter(pl.col("time_of_purchase") >= dt.date(2025, 6, 1))
  coffees.filter(pl.col("time_of_purchase") >= pl.date(2025, 6, 1))  # asume 00:00:00
  coffees.filter(pl.col("time_of_purchase") >= dt.datetime(2025, 6, 1, 12, 30, 45))
  coffees.filter(pl.col("time_of_purchase") >= pl.datetime(2025, 6, 1, 12, 30, 45))
  coffees.filter(
      pl.col("time_of_purchase").is_between(
          dt.datetime(2026, 10, 5, 9), dt.datetime(2026, 10, 5, 16)
      )
  )
  ```
- **Componentes temporales con `.dt`:**
  ```python
  coffees.filter(pl.col("time_of_purchase").dt.hour() < 9)
  coffees.filter(pl.col("time_of_purchase").dt.time() < dt.time(9, 0))
  ```

---

## 4. Filtrado con Valores Faltantes (`null`)

**Punto delicado:** cualquier comparación normal (`==`, `!=`) con `null` devuelve `null`, y `filter` **descarta** las filas donde la condición es `null`.

- `pl.col("coffee_name") != "Mocha"` **descarta también los nulos**.
- Para conservar todo lo que no sea `"Mocha"` **incluyendo nulos**: `pl.col("coffee_name").ne_missing("Mocha")`.
- `pl.col("coffee_name").eq(None)` **no funciona** -> usar `.eq_missing(None)` o la forma idiomática:
  - `coffees.filter(pl.col("coffee_name").is_null())`
  - `coffees.filter(pl.col("coffee_name").is_not_null())`

---

## 5. Filtrado de Valores Únicos y Duplicados

- `pl.col("col").is_unique()`: `True` solo para valores que aparecen **exactamente 1 vez** en toda la columna.
- `pl.col("col").is_duplicated()`: `True` para todas las filas cuyo valor aparece **más de 1 vez** (incluye la primera aparición).
- `pl.col("col").is_first_distinct()`: `True` solo en la **primera aparición** de cada valor distinto (uno por categoría; útil para "primer registro" si el DF está ordenado).
- `pl.col("col").is_last_distinct()`: `True` solo en la **última aparición** de cada valor distinto (útil para "registro más reciente" si el DF está ordenado por tiempo).

---

## 6. Expresiones Condicionales: `pl.when`, `.then`, `.otherwise`

Equivalente a `if-elif-else` o `CASE WHEN` de SQL. Usar `pl.lit(...)` para valores literales constantes. Sin `.otherwise(...)`, las filas no coincidentes reciben `null`.

```python
coffees.with_columns(
    pl.when(pl.col("milk_type") == "Oat")
      .then(pl.lit("Creamy"))
    .when(pl.col("milk_type") == "Almond")
      .then(pl.lit("Watery"))
    .otherwise(pl.lit("Delicious"))
    .alias("description")
)
```

---

## 7. Particionado de DataFrames (`partition_by`)

Divide un `DataFrame` en varios según los valores únicos de una o más columnas (acepta nombres `str` o `list[str]`, **no** expresiones):

- **Como lista:** `coffees.partition_by("coffee_name")`
- **Como diccionario (`as_dict=True`):** las claves son **siempre tuplas** (para soportar particionamiento por múltiples columnas):
  ```python
  por_cafe = coffees.partition_by("coffee_name", as_dict=True)
  por_cafe[("Mocha",)]

  por_cafe_leche = coffees.partition_by(["coffee_name", "milk_type"], as_dict=True)
  por_cafe_leche[("Americano", "Soy")]
  ```
