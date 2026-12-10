---
name: polars-joins-y-reshaping
description: Combine Polars DataFrames using `join` (`inner`, `full`, `left`, `right`, `semi`, `anti`, `cross`, `on`/`left_on`/`right_on`, `suffix`, `coalesce`, `validate`) and `join_asof` (`strategy`, `tolerance`), and reshape between wide and tall tables using `unpivot`, `pivot` (`aggregate_function`, `pl.element()`), and `pl.mean_horizontal` strictly as taught in `joins.ipynb` and `reshaping.ipynb`. Activate whenever joining tables, finding orphan/unmatched records, aligning time-series timestamps, or pivoting/unpivoting data.
---

# Polars: Joins (`join`, `join_asof`) y Reshaping (`unpivot`, `pivot`)

**Notebooks fuente:** `joins.ipynb`, `reshaping.ipynb`.  
**Restricción de examen:** Utilizar únicamente los tipos de join, parámetros y operaciones de reestructuración documentados en esta skill.

---

## 1. Estrategias de `df.join(other, ...)` (`joins.ipynb`)

**Regla sobre nulos:** en `join`, los valores `null` **NO coinciden** con otros `null` (excluidos por defecto).

| `how` | Qué conserva | Caso típico del curso |
|---|---|---|
| `"inner"` | Solo filas con clave coincidente en **ambas** tablas. | Intersección (`users` × `watch_history`). |
| `"full"` | Todas las filas de **ambas** tablas (`null` donde no hay coincidencia). | Detectar **registros huérfanos** filtrando `.is_null()` de uno u otro lado. |
| `"left"` | Todas las filas de la tabla **izquierda** + coincidencias de la derecha (`null` si no existe). | Enriquecer `support` con datos de `users`. |
| `"right"` | Todas las filas de la tabla **derecha** + coincidencias de la izquierda. | Mismo concepto con la tabla derecha como fuente de verdad. |
| `"semi"` | Solo filas de la tabla **izquierda** que SÍ tienen coincidencia en la derecha (**NO añade columnas** de la derecha). | Filtro por existencia (usuarios que abrieron al menos 1 ticket). |
| `"anti"` | Solo filas de la tabla **izquierda** que NO tienen coincidencia en la derecha (**NO añade columnas**). | Películas que ningún usuario ha visto; usuarios sin tickets. |
| `"cross"` | Producto cartesiano (cada fila izq. × cada fila der.; **no usa `on`**). | Todas las combinaciones posibles (`plans` × `movies`). |

### Parámetros clave de `join`
- **Claves de unión:**
  - Mismo nombre en ambas tablas: `on="user_id"` o `on=["store_id", "product_id"]`.
  - Nombres distintos: `left_on="id", right_on="user_id"` (o listas de columnas).
- **Columnas duplicadas (`suffix`):** por defecto Polars añade `_right`; personalizable con `suffix="_from_plans"`.
- **Conservar ambas columnas clave (`coalesce`):** por defecto en `inner` join Polars omite la clave derecha; pasar `coalesce=False` para conservar ambas.
- **Control de calidad de cardinalidad (`validate`):** lanza `ComputeError` si hay duplicados inesperados:
  - `"m:m"` (defecto, sin validación)
  - `"1:1"` (clave única en ambos)
  - `"1:m"` (clave única en el izquierdo)
  - `"m:1"` (clave única en el derecho)

```python
# Ejemplo: detectar huérfanos con full join
users.join(
    plans,
    how="full",
    left_on="subscription_plan_id",
    right_on="id",
    suffix="_from_plans",
).filter(pl.col("id_from_plans").is_null())

# Ejemplo: películas que ningún usuario vio
movies.join(watch_history, how="anti", left_on="id", right_on="movie_id")
```

---

## 2. Unión Temporal Aproximada: `join_asof`

Empareja cada fila del izquierdo con la fila **más cercana** del derecho en lugar de coincidencia exacta (ideal para series temporales).

**REQUISITO OBLIGATORIO:** ordenar **ambos** DataFrames de forma ascendente por sus columnas de unión antes de llamar `join_asof`:
```python
outages = pl.read_csv("outages.csv", try_parse_dates=True).sort("timestamp")
checks = pl.read_csv("uptime_checks.csv", try_parse_dates=True).sort("check_timestamp")

outages.join_asof(
    checks,
    left_on="timestamp",
    right_on="check_timestamp",
    strategy="nearest",  # "backward" (defecto), "forward", "nearest"
    tolerance="3m",      # opcional: ms, m, h, d, w, mo, q, y (combinables: "6d7h5m")
)
```
- `strategy="backward"` (defecto): última fila derecha con clave `<=` clave izquierda.
- `strategy="forward"`: primera fila derecha con clave `>=` clave izquierda.
- `strategy="nearest"`: menor distancia (en empate exacto al medio, redondea hacia arriba / forward).
- `tolerance`: ventana máxima permitida; si no hay coincidencia dentro de la tolerancia, rellena con `null`.

---

## 3. Reestructuración: Ancho ↔ Alto (`reshaping.ipynb`)

- **DataFrame ancho (*wide*):** una misma variable repartida en varias columnas (ej. `Jan`, `Feb`, `Mar`).
- **DataFrame alto (*tall* / *tidy data*):** cada variable en una sola columna y cada fila es una observación (formato esperado por `group_by`, `filter`, `join`).

### `unpivot` (Ancho → Alto)
```python
sales.unpivot(
    index=["store_id", "location"],
    on=["Jan", "Feb", "Mar", "Apr", "May", "Jun"],  # si se omite, toma todas las demás columnas
    variable_name="month",                          # por defecto "variable"
    value_name="sales",                             # por defecto "value"
)
```

### `pivot` (Alto → Ancho)
```python
grades.pivot(index="student", on="subject", values="score")
```
- **Manejo de duplicados (`aggregate_function`):** si existen múltiples filas para una misma combinación `(index, on)`, `pivot` lanza error por seguridad a menos que indiques `aggregate_function`:
  - Cadenas integradas: `"first"`, `"last"`, `"sum"`, `"min"`, `"max"`, `"mean"`, `"median"`, `"len"`.
  - Expresión personalizada usando **`pl.element()`** (representa los valores de cada celda):
    ```python
    grades.pivot(
        on="subject",
        index="student",
        values="score",
        aggregate_function=pl.element().max() - pl.element().min(),
    )
    ```
- **Cálculos horizontales por fila después de `pivot`:**
  ```python
  p = grades.pivot(on="subject", index="student", values="score", aggregate_function="mean")
  p.with_columns(pl.mean_horizontal(pl.exclude("student")).alias("promedio"))
  ```
