---
name: polars-esquema-y-limpieza
description: Control Polars DataFrame schemas, data types, `cast`, `schema_overrides`, dirty-data detection (`strict=False`), string cleaning (`.str`), `rename`, `.name` namespace, `drop`, and exact value replacement (`Expr.replace`) strictly as taught in `limpiezaDatos.ipynb`. Activate when adjusting dtypes, parsing dirty columns, renaming/dropping columns, or replacing exact values in Polars.
---

# Polars: Ajuste de Esquema, Tipos de Datos y Limpieza (`limpiezaDatos.ipynb`)

**Notebook fuente:** `limpiezaDatos.ipynb`.  
**Restricción de examen:** Utilizar únicamente los tipos, métodos y flujos de limpieza documentados en esta skill.

---

## 1. Tipos de Datos (`dtypes`) en Polars

- **Enteros con signo:** `pl.Int8` (-128..127), `pl.Int16`, `pl.Int32`, `pl.Int64`.
- **Enteros sin signo:** `pl.UInt8` (0..255), `pl.UInt16` (0..65,535), `pl.UInt32`, `pl.UInt64`.
- **Punto flotante y decimal:** `pl.Float32`, `pl.Float64`, `pl.Decimal`.
- **Otros:** `pl.Boolean`, temporales (`pl.Date`, `pl.Time`, `pl.Datetime`, `pl.Duration`), categóricos (`pl.Categorical`, `pl.Enum`), anidados (`pl.List`, `pl.Array`, `pl.Struct`), `pl.String`, `pl.Binary`, `pl.Null`, `pl.Object`.

---

## 2. `schema_overrides` vs. `cast`

- **`schema_overrides`** (parámetro en `pl.read_csv`, `pl.scan_csv`, `pl.DataFrame`): fija los tipos **al leer/crear** los datos (evita que la inferencia sobre las primeras 100 filas elija mal).
  ```python
  employees = pl.read_csv(
      "employees.csv",
      schema_overrides={"years_at_company": pl.Int8, "start_date": pl.Date},
  )
  ```
  - **TRAMPA:** un nombre de columna mal escrito en `schema_overrides` se **ignora en silencio** sin lanzar error.
  - También acepta una lista de tipos (`schema_overrides=[pl.String] * 6`) o `infer_schema=False` para leer todo como texto.
  - Para fechas ISO 8601 en CSV: `pl.read_csv("employees.csv", try_parse_dates=True)`.
- **`cast`** (método de `DataFrame` o `Expr`): convierte columnas **que ya existen**.
  - A nivel `DataFrame` (acepta columnas o selectores `cs`):
    ```python
    employees.cast({"years_at_company": pl.UInt8, "start_date": pl.Date})
    employees.cast({cs.integer(): pl.Int32})
    ```
  - A nivel `Expr` (dentro de `select` / `with_columns`):
    ```python
    employees.select(
        pl.col("start_date").cast(pl.Date),
        (pl.col("salary") * 1.1).cast(pl.UInt32).alias("salario_UInt32"),
    )
    ```

### Reglas críticas de conversión con `cast`
1. **Cuidado con desbordamiento (`overflow`):** usar `UInt16` para salarios > 65,535 falla o desborda; elegir tamaño suficiente (`UInt32`, `Int64`).
2. **Decimales → enteros:** `cast(pl.Int64)` **trunca**, NO redondea (`1.9` → `1`, `-1.9` → `-1`). Para redondear usar primero `.round().cast(pl.Int64)`.
3. **Números → booleanos:** `0` → `False`; cualquier otro valor → `True`.
4. **Texto → fecha:** `cast(pl.Date)` **solo funciona con formato ISO** (`"2024-01-15"`). Para formatos personalizados usar `.str.to_date("%d/%m/%Y")`.
5. **Texto → categorías:**
   - `pl.col("department").cast(pl.Categorical)`: infiere categorías en tiempo de ejecución.
   - `pl.col("department").cast(pl.Enum(["Sales", "CEO", ...]))`: estricto, valida que no aparezcan valores fuera de la lista declarada.

---

## 3. Flujo de Diagnóstico y Limpieza de Datos Sucios

1. **Leer todo como texto:**
   ```python
   df_str = pl.read_csv("archivo.csv", infer_schema=False)
   ```
2. **Detectar filas problemáticas con `strict=False`:**
   ```python
   df_str.filter(
       pl.col("salary").cast(pl.Int64, strict=False).is_null()
       & pl.col("salary").is_not_null()
   )
   ```
3. **Limpiar explícitamente y convertir con `strict=True` (por defecto):**
   ```python
   limpio = df_str.with_columns(
       pl.col("salary")
       .str.strip_chars()
       .str.replace_all(r"\.", "")
       .replace("N/A", None)
       .cast(pl.UInt64)
   )
   ```

---

## 4. Renombrar Columnas (`rename` y namespace `.name`)

- **`df.rename(...)`** cambia nombres sin tocar datos, tipos ni posición (retorna nuevo `DataFrame`, no muta el original):
  - Diccionario: `employees.rename({"years_at_company": "years", "salary": "pay"})`
  - Función: `employees.rename(lambda c: c.replace("_", " ").title())`
- **Namespace `.name`** (dentro de `select` / `with_columns`):
  - `pl.all().name.to_uppercase()`
  - `pl.all().name.to_lowercase()`
  - `pl.all().name.prefix("emp_")`
  - `pl.all().name.suffix("_value")`
  - `pl.all().name.map(lambda c: ...)`

---

## 5. Namespaces de Expresiones en Polars

| Namespace | Tipo | Métodos clave |
|---|---|---|
| `.str` | `String` | `to_uppercase`, `contains`, `replace_all`, `split`, `to_date`, `len_chars`, `strip_chars` |
| `.dt` | `Date`, `Datetime`, `Duration` | `year`, `month`, `weekday`, `strftime`, `truncate`, `offset_by` |
| `.list` | `List` | `len`, `first`, `last`, `get`, `contains`, `join`, `sum` |
| `.arr` | `Array` | Similares a `.list` |
| `.struct` | `Struct` | `field`, `unnest`, `rename_fields` |
| `.cat` | `Categorical` | `get_categories` |
| `.bin` | `Binary` | `encode`, `decode`, `starts_with` |
| `.name` | Nombres de columna | `alias`, `prefix`, `suffix`, `to_uppercase`, `to_lowercase`, `map` |
| `.meta` | La propia expresión | `output_name`, `root_names`, `tree_format` |

---

## 6. Eliminar Columnas (`drop`)

- `drop` elimina **columnas** (NO confundir con `drop_nulls`, que elimina filas) y retorna un nuevo `DataFrame`:
  - `df.drop("email", "start_date")`
  - `df.drop(cs.numeric())`, `df.drop(cs.starts_with("s"))`, `df.drop(pl.col("^.*_date$"))`
- Solo acepta nombres o selectores de columnas (no expresiones de cálculo); falla si la columna no existe.

---

## 7. Reemplazo Exacto de Valores (`Expr.replace`)

- Sustituye valores por **coincidencia exacta de valor completo** (no subcadenas).
- Solo existe como **expresión** (`pl.col(...).replace(...)` dentro de `select`/`with_columns`); no existe `DataFrame.replace`.
- Formas admitidas:
  ```python
  pl.col("department").replace(old=["HR", "Engineering"], new=["Human Resources", "Tech"])
  pl.col("department").replace({"HR": "Human Resources", "Engineering": "Tech"})
  pl.col("department").replace(["ventas", "Sistemas"], "Otro")
  ```
