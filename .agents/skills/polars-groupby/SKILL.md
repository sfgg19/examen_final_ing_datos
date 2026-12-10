---
name: polars-groupby
description: Aggregate Polars DataFrames using `group_by().agg()`, conditional aggregations, `sort_by`, `group_by_dynamic`, `upsample`, window functions with `.over()` (`order_by`, `mapping_strategy`), and `rank` methods strictly as taught in `02_12_GroupBy.ipynb`. Activate whenever grouping rows, aggregating by time windows, filling time gaps, computing per-group window metrics, or ranking with ties.
---

# Polars: `group_by`, `group_by_dynamic`, Ventanas (`.over`) y `rank`

**Notebook fuente:** `02_12_GroupBy.ipynb`.  
**Restricción de examen:** Utilizar únicamente los métodos, parámetros y patrones documentados en esta skill.

---

## 1. Contexto `group_by(...).agg(...)`

Divide las filas en grupos y **colapsa** cada grupo a **una sola fila** (equivalente a `GROUP BY` en SQL).

- **Uso básico y múltiples agregaciones (ejecutadas en paralelo):**
  ```python
  sales.group_by("region").agg(
      pl.col("total_price").sum().alias("ventas"),
      pl.col("quantity").sum().alias("unidades"),
      pl.len().alias("transacciones"),
      pl.col("total_price").mean().alias("precio_medio"),
      pl.col("product_id").n_unique().alias("productos"),
  )
  ```
- **Reglas clave:**
  - **Orden no garantizado** (procesamiento en paralelo): usar `maintain_order=True` para preservar orden de primera aparición, o encadenar `.sort(...)` al final (más común).
  - **Ordenar por `pl.Enum`:** se ordena según el orden en que se declararon sus categorías, NO alfabéticamente.
  - **Nombres únicos:** dos agregaciones sobre la misma columna chocan si no usas `.alias(...)`.
  - **Conteos:** `pl.len()` (filas del grupo), `pl.col("c").count()` (no nulos), `pl.col("c").null_count()` (nulos).
  - **Nulos en clave de agrupación:** los `null` forman su propio grupo (a diferencia de `join`). Si no quieres ese grupo, usa `.drop_nulls("col")` antes o `.filter(...)` después.
  - **Equivalente a `HAVING` de SQL:** encadenar `.filter(...)` después de `.agg(...)`.
- **Agrupar por varias columnas o por expresiones:**
  ```python
  sales.group_by("region", "sales_channel", maintain_order=True).agg(pl.col("total_price").sum())

  # Por mes conservando año (preferir dt.truncate sobre dt.month si hay varios años)
  sales.group_by(
      pl.col("purchase_date").dt.truncate("1mo").alias("month"),
      maintain_order=True,
  ).agg(pl.col("total_price").sum())

  # Por condición booleana
  sales.group_by((pl.col("total_price") >= 500).alias("gran_venta")).agg(pl.len())
  ```

### Expresiones avanzadas dentro de `.agg(...)`
- **Sin reducir → columna `List`:** `pl.col("product_id")`, `pl.col("product_id").unique(maintain_order=True)`, `pl.col("total_price").top_k(2).sort(descending=True)`.
- **Agregaciones condicionales (`Expr.filter` dentro de `agg`):**
  ```python
  sales.group_by("region").agg(
      pl.col("total_price").sum().alias("total"),
      pl.col("total_price").filter(pl.col("sales_channel") == "Online").sum().alias("online"),
  )
  ```
- **Valor asociado con `sort_by`:**
  ```python
  sales.group_by("region").agg(
      pl.col("product_id").sort_by("total_price", descending=True).first().alias("top_producto"),
      pl.col("purchase_date").min().alias("primera"),
      pl.col("purchase_date").max().alias("ultima"),
  )
  ```
- **Top-N filas completas por grupo:** ordenar primero y usar `.group_by(...).head(n)`:
  ```python
  sales.sort("total_price", descending=True).group_by("region", maintain_order=True).head(1)
  ```
- **Atajos directos sobre `GroupBy`:** `.len()`, `.first()`, `.last()`, `.sum()` (en `.agg()` preferir `cs.numeric().sum().name.suffix("_sum")` en vez de `.sum()` ciego sobre todas las columnas).

---

## 2. Ventanas Temporales: `group_by_dynamic` y `upsample`

**REQUISITO OBLIGATORIO:** ordenar el DataFrame **de forma ascendente** por la columna temporal antes de llamar `group_by_dynamic` (`.sort("purchase_date")`).

```python
sales.group_by_dynamic("purchase_date", every="1mo", include_boundaries=True).agg(
    pl.col("total_price").sum(),
    pl.len(),
)
```

- **Códigos de intervalo (`every`, `period`, `offset`):** `ns`, `us`, `ms`, `s`, `m` (**minuto**), `h`, `d`, `w`, `mo` (**mes calendario**), `q`, `y`. Combinables (`"1d12h"`). **Cuidado:** `m` = minuto, `mo` = mes.
- **Parámetros clave:**
  - `every`: cada cuánto empieza una nueva ventana.
  - `period`: duración de cada ventana (por defecto igual a `every`; si `period > every` hay solapamiento; si `period < every` hay huecos).
  - `offset`: desplaza el inicio de todas las ventanas (ej. `offset="14d"` para meses fiscales desde el día 15).
  - `start_by`: `"window"` (defecto: día 1 para meses, lunes para semanas), `"datapoint"` (desde el primer dato), o día de semana (`"sunday"`, `"monday"`, ...).
  - `group_by="region"`: crea ventanas independientes dentro de cada grupo.
  - `include_boundaries=True`: agrega `_lower_boundary` (incluido) y `_upper_boundary` (excluido).
- **Ventanas vacías y `upsample`:** `group_by_dynamic` omite periodos sin filas. Para rellenar huecos temporales:
  ```python
  (
      sales.group_by_dynamic("purchase_date", every="1w")
      .agg(pl.col("total_price").sum())
      .upsample("purchase_date", every="1w")
      .fill_null(0)  # solo cuando ausencia significa 0 (ej. ventas); NO para promedios
  )
  ```

---

## 3. Funciones de Ventana: `.over(...)`

Calcula por grupo **conservando todas las filas originales** (equivalente a `OVER (PARTITION BY ...)` en SQL). Se usa dentro de `with_columns`, `select` o `filter`.

- **Comparar cada fila con su grupo:**
  ```python
  sales.with_columns(
      pl.col("total_price").sum().over("region").alias("region_total"),
      (pl.col("total_price") / pl.col("total_price").sum().over("region") * 100)
      .round(1)
      .alias("pct_region"),
      (pl.col("total_price") - pl.col("total_price").mean().over("region"))
      .round(1)
      .alias("vs_media"),
      pl.len().over("region").alias("n_region"),
  )
  ```
- **Múltiples claves o expresión:** `.over("region", "sales_channel")`, `.over(pl.col("purchase_date").dt.month())`.
- **Rankings y acumulados con `order_by`:** cuando una expresión depende del orden (`cum_sum`, `shift`, `diff`), indicar siempre `order_by` (no asumir que el DF viene ordenado):
  ```python
  df.with_columns(
      pl.col("total_price").rank("ordinal", descending=True).over("region").alias("rank"),
      pl.col("total_price").cum_sum().over("region", order_by="purchase_date").alias("acumulado"),
  )
  ```
- **`.over()` dentro de `filter`:**
  ```python
  # Venta más grande de cada región
  sales.filter(pl.col("total_price") == pl.col("total_price").max().over("region"))
  # Top 2 por región
  sales.filter(pl.col("total_price").rank("dense", descending=True).over("region") <= 2)
  # Regiones con al menos 3 transacciones (conservando filas individuales)
  sales.filter(pl.len().over("region") >= 3)
  ```
- **`mapping_strategy`** (cuando la expresión cambia la longitud del grupo, como `.unique()` o `.head(2)`):
  - `"group_to_rows"` (defecto): exige 1 valor por grupo o 1 por fila (si no, `ShapeError`).
  - `"join"`: guarda el resultado como **lista** repetida en cada fila del grupo (`pl.col("product_id").unique().over("region", mapping_strategy="join").alias("product_ids")`).
  - `"explode"`: expande en filas nuevas (no conserva orden original).
- **Cuidado:** usar siempre `.alias(...)` en `with_columns`, de lo contrario reemplaza la columna original.

---

## 4. Métodos de Empate en `rank(method, descending=...)`

Ejemplo sobre `[90, 85, 85, 70, 85, 60]` con `descending=True` (tres empates en 85):

| Método | Comportamiento ante empates | Resultado para `85` y siguiente (`70`) |
|---|---|---|
| `"average"` (defecto) | Media de las posiciones ocupadas | `3.0`, luego `5.0` |
| `"min"` | Ranking deportivo: menor posición y salta puestos | `2`, luego `5` |
| `"max"` | Peor posición del empate | `4`, luego `5` |
| `"dense"` | Empatados comparten número, **sin huecos** | `2`, luego `3` |
| `"ordinal"` | Números únicos según orden de aparición | `2, 3, 4`, luego `5` |
| `"random"` | Números únicos desempatando al azar (usar `seed`) | `2, 3, 4` al azar |
