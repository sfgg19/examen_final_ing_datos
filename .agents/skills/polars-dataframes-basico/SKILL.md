---
name: polars-dataframes-basico
description: Create, read, inspect, select, transform, sample, slice, compute math/cumulative operations, add columns with `with_columns`, and sort Polars DataFrames strictly as taught in `polars.ipynb`. Activate for any foundational Polars DataFrame construction, column selection (`pl.col`, `polars.selectors`), expressions vs contexts, row/item extraction, or sorting.
---

# Polars: DataFrames I, Expresiones, Contextos, `select`, `with_columns` y `sort`

**Notebook fuente:** `polars.ipynb`.  
**Restricción de examen:** Utilizar únicamente `polars as pl`, `polars.selectors as cs` y los métodos/patrones documentados en esta skill. Nunca usar `pandas`.

---

## 1. Creación, Lectura e Inspección de DataFrames

- Un `DataFrame` es una tabla bidimensional (colección de `Series` de **igual longitud**). **No tiene índice implícito** (a diferencia de Pandas).
- **Desde diccionario:**
  ```python
  import polars as pl

  df = pl.DataFrame({"id": [1, 2, 3], "credit_score": [3.4, 6.8, 9.2]})
  ```
- **Desde CSV:**
  ```python
  employees = pl.read_csv("employees.csv", try_parse_dates=True)
  pl.read_csv("employees.csv", row_index_name="id", row_index_offset=1)
  ```
- **Índice explícito de fila:** `df.with_row_index(name="index", offset=1)`.
- **Inspección:**
  - `df.head(n)` / `df.limit(n)` (alias), `df.tail(n)`
  - `df.columns`, `df.dtypes`, `df.schema`
  - `df.height`, `df.width`, `df.shape`
  - `df.describe()` (más útil sobre columnas numéricas: `df.select(pl.col(pl.Int64)).describe()`)
  - `df1.equals(df2)` (igualdad exacta de columnas, filas y valores)

---

## 2. Expresiones (`pl.Expr`) vs. Contextos de Ejecución

- **Expresión:** receta componible y reutilizable (`pl.col("precio") * 1.21`); no calcula nada hasta ejecutarse dentro de un contexto.
- **Contextos principales:**
  1. `select(...)`: devuelve **solo** las columnas generadas por las expresiones. Todas deben tener igual longitud, salvo **escalares** (agregaciones o `pl.lit(...)`), que se expanden (*broadcast*). Si todas son agregaciones, retorna 1 fila.
  2. `with_columns(...)`: conserva **todas** las columnas originales y añade o reemplaza las indicadas.
  3. `filter(...)`: recibe expresión booleana y conserva filas `True`.
  4. `group_by(...).agg(...)`: evalúa expresiones dentro de cada grupo.
- **Misma expresión, distinto contexto:** `pl.col("salario").mean()` produce 1 valor en `select`, se repite en todas las filas en `with_columns` y calcula 1 media por grupo en `group_by().agg()`.

---

## 3. Proyección y Selección de Columnas (`select` y `polars.selectors`)

```python
import polars.selectors as cs
```

- **Strings y `pl.col`:**
  - `df.select("name", "salary")` o `df.select(["name", "salary"])`
  - `df.select(pl.col("name"), pl.col("salary"))` o `df.select(pl.col("name", "salary"))` (evitar redundancia de listas dentro de `pl.col` si no hace falta).
  - Mezclando: `df.select("name", (pl.col("salary") * 1.1).alias("salary_bonus"))`.
- **Por regex en `pl.col`:** el patrón **debe empezar con `^` y terminar con `$`**:
  - `df.select(pl.col("^.*_(at_company|date)$"))`
- **Por tipo de dato:**
  - `pl.col(pl.Int64)`, `pl.col(pl.String)`, `pl.col(pl.Int64, pl.String)`
  - Selectores: `cs.numeric()`, `cs.integer()`, `cs.string()`, `cs.by_dtype(pl.Int64)`
- **Por nombre/posición con `cs`:**
  - `cs.starts_with("s")`, `cs.ends_with("_date")`, `cs.contains("a")`, `cs.matches("^(name|email)$")`
  - `cs.by_index(0, 3)`, `cs.first()`, `cs.last()`, `cs.by_name("name")`
  - Operaciones de conjuntos en selectores: unión `|`, intersección `&`, diferencia `-`, complemento `~`.
- **Todas o excluyendo:**
  - Todas: `pl.all()`, `pl.col("*")`, `cs.all()`, `"*"`
  - Excluir: `pl.exclude("email", "start_date")`, `pl.all().exclude("email")`, `~cs.by_name("email")`, `cs.all() - cs.numeric()`.
- **Renombrar en `select`:**
  - **Preferido (buena práctica del docente):** `.alias("nuevo_nombre")` envolviendo toda la expresión entre paréntesis: `(pl.col("salary") / 12).round(2).alias("salario_mensual")`.
  - Evitar keyword arguments (`nombre=pl.col("name")`) porque confunde con parámetros.
  - Renombrado masivo con `.name`: `.name.to_uppercase()`, `.name.suffix("_num")`, `.name.prefix("emp_")`, `.name.map(lambda c: ...)`.
  - **Regla:** no se permiten dos columnas con el mismo nombre en un mismo `select`.

---

## 4. Conteo de Valores

- `pl.col("col").len()` -> total de filas (incluye nulos), tipo `u32`.
- `pl.col("col").count()` -> solo valores presentes (no nulos), tipo `u32`.
- `pl.col("col").null_count()` -> cantidad de nulos, tipo `u32`.
- `pl.len()` -> conteo de filas del DataFrame o grupo.
- Aplicado a todas: `df.select(pl.all().n_unique())`, `df.select(pl.all().null_count())`.

---

## 5. Extracción de Filas, Celdas y Muestras

| Método | Qué devuelve | Uso típico |
|---|---|---|
| `df.row(i)` / `df.row(i, named=True)` | Tupla o `dict` (sale de Polars) | Extraer 1 fila a Python. |
| `df.row(by_predicate=expr, named=True)` | Tupla o `dict` | Buscar 1 fila única (lanza error si hay 0 o >1 coincidencias). |
| `df.item()` / `df.item(fila, "col")` / `df.item(fila, col_idx)` | Escalar Python (`int`, `float`, `str`, etc.) | Extraer un único valor de un DF `(1, 1)` o celda específica. |
| `df.slice(offset, length=None)` | `DataFrame` | Rango contiguo (`df[1:3]` por Duck Typing). |
| `df.select(pl.all().gather([0, 100, -1]))` | `DataFrame` | Índices específicos no contiguos o dinámicos (ej. `.gather(pl.col("salary").arg_min())`). |
| `df.gather_every(n, offset=0)` | `DataFrame` | 1 de cada `n` filas (`df[1::2]` por Duck Typing). |
| `df.sample(n=3)` / `df.sample(fraction=0.01)` | `DataFrame` | Muestra aleatoria por cantidad o proporción. |

---

## 6. Operaciones Matemáticas y Acumulativas

- **Operadores (y métodos equivalentes):** `+` (`add`), `-` (`sub`), `*` (`mul`), `/` (`truediv`), `//` (`floordiv`), `**` (`pow`), `%` (`mod`), `.round(2)`.
- Operaciones con `null` producen `null`. Entre columnas: `(pl.col("salary") * pl.col("years_at_company")).alias("total_spend")`.
- Conversión automática entero * flotante → flotante.
- **Acumulativas:** `cum_sum()`, `cum_count()` (excluye nulos), `cum_max()`, `cum_min()`, `cum_prod()`, `pct_change()`.

---

## 7. Contexto `with_columns` (Regla de Paralelismo)

- Si el nombre de salida es nuevo → añade columna al final. Si ya existe → **reemplaza la columna original en su misma posición**.
- **REGLA CRÍTICA:** todas las expresiones dentro de una misma llamada `with_columns(...)` se evalúan **en paralelo** sobre el DataFrame original. Una expresión **NO puede usar** una columna creada en esa misma llamada.
- **Solución:** encadenar llamadas `with_columns`:
  ```python
  df = (
      employees
      .with_columns((pl.col("salary") * 1.05).alias("new_salary"))
      .with_columns((pl.col("new_salary") / 52).alias("new_salary_per_week"))
  )
  ```

---

## 8. Ordenamiento con `sort`

- `df.sort("salary")` (ascendente por defecto).
- `df.sort("salary", descending=True)` (descendente).
- Múltiples criterios: `df.sort(["department", "salary"], descending=[False, True])`.
- **TRAMPA DEL NOTEBOOK:** para ordenar filas completas usa `df.sort("salary", descending=True)`. **NO** uses `df.with_columns(pl.col("salary").sort(descending=True))`, ya que eso ordenaría solo esa columna desalineándola del resto de columnas.
