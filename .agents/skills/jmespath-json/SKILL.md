---
name: jmespath-json
description: Handle JSON serialization/deserialization (`json`), HTTP JSON APIs (`requests`), and declarative JSON querying with `jmespath.search` strictly as taught in `jmespath.ipynb` (dot notation, list slicing, projections, multi-select list/hash, pipes, filters, built-in functions, `@`, `&`, and combining with Python for arithmetic). Activate whenever reading, querying, filtering, or restructuring JSON data.
---

# JSON y Consultas Declarativas con JMESPath

**Notebook fuente:** `jmespath.ipynb`.  
**Restricción de examen:** Utilizar únicamente `json`, `requests` y `jmespath` siguiendo los patrones exactos documentados en esta skill.

---

## 1. JSON en Python (`json`) y vía HTTP (`requests`)

El elemento raíz de un JSON válido debe ser un objeto (`{...}`) o un array (`[...]`).

- **Serialización (Python → JSON):**
  - A cadena: `json_string = json.dumps(data, indent=3)`
  - A archivo:
    ```python
    with open("data.json", "w") as write_file:
        json.dump(data, write_file)
    ```
- **Deserialización (JSON → Python):**
  - Desde cadena: `data_desde_json = json.loads(json_string)`
  - **Importante:** serialización y deserialización **no son perfectamente inversas** (por ejemplo, una `tuple` en Python se serializa como array JSON y al deserializarse vuelve como `list`).
- **JSON desde API HTTP:**
  ```python
  import requests

  response = requests.get(URL)
  datos = response.json()  # Equivalente a json.loads(response.text)
  ```

---

## 2. Regla Crítica de `jmespath.search()`

```python
import jmespath

resultado = jmespath.search("a.b.c.d", objeto_python)
```

- **TRAMPA DEL NOTEBOOK:** `jmespath.search(expr, data)` debe recibir un **`dict` o `list` de Python**, **NUNCA una cadena JSON** (`str`). Si pasas `json.dumps(objeto)`, retorna `None` silenciosamente sin lanzar error. Deserializa primero con `json.loads(...)` o `response.json()`.

---

## 3. Acceso Básico, Índices y Combinación

- **Campos y acceso anidado (dot notation):** `"a"`, `"a.b"`, `"a.b.c.d"`.
- **Listas, índices y slicing:**
  - `"[1]"`, `"[-1]"`
  - `"[1:4]"`, `"[::2]"`, `"[::-1]"`
- **Objetos y listas combinados:** `"a.b.c[0].d[1][1]"`.

---

## 4. Proyecciones y Multi-Select

- **Proyección sobre lista de objetos (`[*]` o slice):**
  - `"persons[*].age"`
  - `"persons[:2].name"`
- **Proyección sobre valores de un objeto (`*`):**
  - `"ops.*.numArgs"` (extrae `numArgs` de cada clave bajo `ops`, omitiendo objetos que no tengan ese campo).
- **Multi-select como lista (`[expr1, expr2]`):**
  - `"persons[:2].[name, cityOfBirth.country, cityOfBirth.city]"`
- **Multi-select como diccionario/objeto (`{clave: expr, ...}`):**
  - `"persons[:2].{name: name, country: cityOfBirth.country}"`
  - Ejemplo real del notebook (USGS GeoJSON):
    ```python
    jmespath.search(
        "features[?properties.mag > `3.0`].{magnitud: properties.mag, lugar: properties.place, titulo: properties.title}",
        earthquakes,
    )
    ```

---

## 5. Encadenamientos (Pipe `|`)

La expresión a la derecha de `|` opera sobre el resultado producido por la expresión izquierda (detiene la proyección previa):

```python
jmespath.search("persons[:2].name | [1]", persons_data)
jmespath.search("empleados[0] | keys(@)", data)
```

---

## 6. Filtros (`[?...]`)

- **Operadores relacionales:** `==`, `!=`, `<`, `<=`, `>`, `>=`
- **Operadores lógicos:** `&&`, `||`, `!`
- **Literales en filtros:**
  - Strings con comillas simples: `'BO'`
  - **Números / booleanos / literales JSON entre backticks:** `` `20` ``, `` `3.0` ``

```python
jmespath.search(
    "persons[?cityOfBirth.country == 'BO' && age > `20`].name",
    persons_data,
)
```

---

## 7. Nodo Actual (`@`), Expresión-Referencia (`&`) y Funciones Incorporadas

- **`@` (nodo actual):** representa el elemento que se está evaluando en ese punto (`empleados[?@.edad > `30`]`, `keys(@)`, `values(@)`). Es implícito al acceder a campos directos, pero obligatorio al pasar el objeto completo a una función.
- **`&` (expresión-referencia / lambda diferida):** pasa una expresión sin evaluar a funciones que comparan cada elemento (`sort_by`, `max_by`, `min_by`):
  ```python
  jmespath.search("sort_by(persons, &age)", persons_data)
  jmespath.search("max_by(persons, &age)", persons_data)
  ```
- **Funciones incorporadas vistas en el notebook:**
  - `length(persons)`
  - `keys(@)`
  - `values(@)` / `registros[*].values(@)`
  - `sort_by(lista, &campo)`, `max_by(lista, &campo)`, `min_by(lista, &campo)`
  - `contains(lista_o_string, 'valor')` — retorna `True`/`False`; es **sensible a mayúsculas/minúsculas**:
    ```python
    jmespath.search("empleados[?contains(@.habilidades, 'python')].nombre", data)
    jmespath.search("contains(values(respuestas), 'no')", data)
    ```
  - `join(separador, lista_strings)` — argumentos al revés respecto a Python `str.join()`:
    ```python
    jmespath.search("join(', ', nombres)", data)
    jmespath.search("join(', ', sort_by(empleados, &edad)[*].nombre)", data)
    ```

---

## 8. Limitación Clave: Sin Aritmética en JMESPath

**JMESPath solo trabaja con campos, funciones y literales; NO soporta operaciones aritméticas** (ej. `&(precio - descuento)` falla).

**Solución del notebook — combinar JMESPath con Python:**
```python
items = jmespath.search("productos", productos)
mas_barato = min(items, key=lambda p: p["precio"] - p["descuento"])
```
