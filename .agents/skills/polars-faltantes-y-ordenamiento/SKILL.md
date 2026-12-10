---
name: polars-faltantes-y-ordenamiento
description: Handle missing values (`null_count`, `fill_null`, `drop_nulls`, `interpolate`), ranking/extremes (`top_k`, `bottom_k`, `rank`), uniqueness (`n_unique`, `unique`), and frequency tables (`value_counts` + `unnest`) in Polars strictly as taught in `faltantes.ipynb`. Activate when imputing/dropping nulls, deduplicating rows, finding top/bottom k values, or counting value frequencies.
---

# Polars: Datos Faltantes, Duplicados, Rankings y Conteos (`faltantes.ipynb`)

**Notebook fuente:** `faltantes.ipynb`.  
**Restricción de examen:** Utilizar únicamente los métodos y parámetros documentados en esta skill.

---

## 1. Inspección y Relleno de Nulos (`null_count` y `fill_null`)

- **Conteo de nulos por columna:** `df.null_count()`.
- **Con valor fijo:**
  ```python
  df.with_columns(pl.col("department").fill_null("Sin asignar"))
  ```
  - **TRAMPA CRÍTICA DE TIPO:** Si el valor de relleno no coincide con el tipo de la columna (ej. `pl.col("salary").fill_null("x")` o `.fill_null(2.5)` en columna `Int64`), **Polars no lanza error**: promueve silenciosamente la columna al supertipo común (`String` o `Float64`). Usar siempre un valor del mismo tipo de la columna.
- **Con una expresión:**
  - Estadístico global: `pl.col("salary").fill_null(pl.col("salary").mean())`
  - Estadístico por grupo usando `.over()`:
    ```python
    df.with_columns(
        pl.col("salary").fill_null(pl.col("salary").mean().over("department"))
    )
    ```
  - Calculado desde otra columna:
    ```python
    df.with_columns(
        pl.col("email").fill_null(pl.col("name").str.to_lowercase() + "@x.com")
    )
    ```
- **Con `strategy`:**
  - `"forward"`: copia el último valor no nulo anterior.
  - `"backward"`: copia el siguiente valor no nulo.
  - `"min"`, `"max"`, `"mean"`: solo funcionan en columnas numéricas.
  - `"zero"`, `"one"`: sobre todo el DataFrame (`df.fill_null(strategy="zero")`), `"zero"` usa el cero de cada tipo (`""` en texto, `1970-01-01` en fechas).
- También mencionado para rellenar valores intermedios numéricos: `interpolate()`.

---

## 2. Eliminación de Filas con Nulos (`drop_nulls`)

`drop_nulls` elimina **filas** (no columnas).

- **Sin argumentos:** elimina cualquier fila que tenga al menos un `null` en cualquier columna: `df.drop_nulls()`.
- **Con `subset` (columna, lista o selector):**
  ```python
  df.drop_nulls("salary")
  df.drop_nulls(["salary", "department"])
  df.drop_nulls(subset=["department", "email"])
  df.drop_nulls(cs.numeric())
  ```
  - **Cuidado:** si un selector (ej. `cs.temporal()`) no coincide con ninguna columna, `drop_nulls` no elimina nada; si pasas un nombre inexistente (`"nope"`), lanza error.
- **Como expresión (`Expr.drop_nulls`):** útil dentro de `group_by().agg(...)` para quitar nulos de los valores agregados (no mezclar en `select` con columnas de diferente longitud):
  ```python
  df.group_by("department").agg(pl.col("name").drop_nulls())
  ```

---

## 3. Extremos y Rankings (`top_k`, `bottom_k`, `rank`, nulos en `sort`)

- `pl.col("salary").top_k(3).alias("top_3_salaries")`: los `k` valores más grandes.
- `pl.col("salary").bottom_k(3).alias("bottom_3_salaries")`: los `k` valores más pequeños.
- `pl.col("precio").rank(descending=True)` (mencionado en ejercicios para clasificar por precio).
- En ordenamiento con nulos al final: `df.sort(["categoria", "precio"], descending=[False, True], nulls_last=True)`.

---

## 4. Valores Distintos y Duplicados (`n_unique` y `unique`)

### `n_unique` (cuenta cuántos distintos hay; **`null` cuenta como un valor distinto**)
- En `DataFrame`:
  - `df.n_unique()` (filas distintas completas)
  - `df.n_unique("name")` / `df.n_unique(["name", "department"])`
- Como expresión:
  - `df.select(pl.col("department").n_unique())`
  - Para excluir nulos del conteo: `df.select(pl.col("department").drop_nulls().n_unique())`
  - En todas las columnas: `df.select(pl.all().n_unique())`
  - Dentro de `group_by`: `df.group_by("department").agg(pl.col("name").n_unique().alias("personas"), pl.len())`

### `unique` (elimina filas duplicadas; orden **no garantizado** sin `maintain_order=True`)
- `df.unique(maintain_order=True)`
- `df.unique(subset="name", keep="first", maintain_order=True)` (acepta `str`, `list[str]` o selectores `cs.*`; falla si la columna no existe).
- Valores de `keep`:
  - `"any"` (por defecto): conserva cualquiera.
  - `"first"`: primera aparición.
  - `"last"`: última aparición.
  - `"none"`: elimina **todas** las filas que tengan duplicado.

---

## 5. Conteo de Frecuencias (`value_counts` + `unnest`)

- `pl.col("department").value_counts()` devuelve una columna de tipo **`Struct`** (pares clave-valor con el valor único y su conteo `count`).
- Para separar el `Struct` en columnas normales del DataFrame, encadenar **`.unnest(...)`**:
  ```python
  df.select(pl.col("department").value_counts(sort=True)).unnest(pl.col("department"))
  ```
- Con proporciones relativas (`normalize=True`, la columna resultante dentro del struct se llama `proportion` en lugar de `count`):
  ```python
  df.select(
      pl.col("department").value_counts(sort=True, normalize=True)
  ).unnest(pl.col("department"))
  ```
