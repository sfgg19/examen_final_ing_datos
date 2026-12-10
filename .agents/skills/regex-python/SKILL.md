---
name: regex-python
description: Use Regular Expressions in Python with the standard `re` module (patterns, classes, metacharacters, anchors, quantifiers, greedy vs lazy, capturing and non-capturing groups, lookarounds, flags, search/match/fullmatch/findall/finditer/sub/split/compile) strictly as taught in `reGex.ipynb` and `expresiones_regulares.ipynb`. Activate when validating, searching, extracting, cleaning, splitting, or substituting text patterns.
---

# Expresiones Regulares en Python (`re`)

**Notebooks fuente:** `reGex.ipynb`, `expresiones_regulares.ipynb`.  
**Restricción de examen:** Utilizar únicamente el módulo estándar `re` y los elementos documentados en esta skill. Siempre usar raw strings `r"..."`.

---

## 1. Sintaxis de Patrones (`reGex.ipynb`)

- **Literal:** `ana` vs `Ana` (sensible a mayúsculas salvo `re.IGNORECASE`).
- **Clases y rangos:**
  - `[oa]`, `[0-9]`, `[a-z]`, `[A-Z][A-Za-z]`
  - Negación: `[^0-9]`
  - Alternancia: `A|Z`
- **Metacaracteres:**
  - `.`: cualquier carácter excepto salto de línea (`\n`).
  - `\.`: escapa el punto literal. **Dentro de `[]` pierde su función de metacarácter** (ej. `[.,]`).
  - `\w` (`[a-zA-Z0-9_]`), `\W` (no word)
  - `\d` (dígito), `\D` (no dígito)
  - `\s` (espacio, `\t`, `\r`, `\n`), `\S` (no espacio)
- **Anclajes (aserciones de ancho cero):**
  - `^`: inicio de cadena (o inicio de línea con `re.MULTILINE`).
  - `$`: fin de cadena (o fin de línea con `re.MULTILINE`).
  - `\b`: límite de palabra (word boundary, ej. `\bp`, `s\b`).
  - `\B`: no límite de palabra.
- **Cuantificadores:**
  - `*` (0 o más), `+` (1 o más), `?` (0 o 1).
  - `{m}` (exactamente `m`), `{m,}` (al menos `m`), `{m,n}` (entre `m` y `n`).
  - **Greedy vs. no greedy (lazy):** por defecto los cuantificadores son *greedy* (consumen lo máximo posible); agregar `?` los vuelve *lazy* (ej. `1(\d)*?`).

---

## 2. Funciones del Módulo `re` (`expresiones_regulares.ipynb`)

```python
import re
```

| Función | Comportamiento | Retorno |
|---|---|---|
| `re.search(pat, texto)` | Busca la **primera** coincidencia en cualquier parte del texto. | `re.Match` o `None` |
| `re.match(pat, texto)` | Busca solo al **principio** del texto (equivalente a `^`). | `re.Match` o `None` |
| `re.fullmatch(pat, texto)` | Exige que **todo** el string coincida (equivalente a `^...$`). | `re.Match` o `None` |
| `re.findall(pat, texto)` | Retorna todas las coincidencias no solapadas. | `list` |
| `re.finditer(pat, texto)` | Retorna un iterador de objetos `re.Match`. | Iterador de `re.Match` |
| `re.sub(pat, repl, texto, count=0)` | Reemplaza coincidencias (todas o hasta `count`). | `str` |
| `re.split(pat, texto, maxsplit=0)` | Divide el texto usando el patrón como separador. | `list[str]` |
| `re.compile(pat, flags=0)` | Compila la regex como objeto reutilizable (`.search()`, `.sub()`, etc.). | `re.Pattern` |

### Métodos del objeto `re.Match`
Verificar siempre `if match is not None:` antes de usar:
- `match.span()`, `match.start()`, `match.end()`
- `match.group()` o `match.group(0)`: coincidencia completa.
- `match.group(1)`, `match.group(2)`: grupos capturados por índice.
- `match.groups()`: tupla con todos los grupos capturados (**no incluye el grupo 0**).
- `match.group('nombre')` y `match.groupdict()`: para grupos nombrados `(?P<nombre>...)`.

---

## 3. Grupos: Captura, Nombrados y Sin Captura

- **Grupo de captura `(...)`:** captura la subcadena para `.group(i)`, `.groups()` o backreferences `\1`, `\2` en `re.sub()`.
  ```python
  match = re.search(r"(\d{2})-(\d{2})-(\d{4})", "fecha 03-09-2026")
  day, month, year = match.groups()
  ```
- **Grupo nombrado `(?P<nombre>...)`:**
  ```python
  match = re.search(r"1(?P<number>\d+)", texto)
  match.group("number")
  match.groupdict()
  ```
- **Grupo sin captura `(?:...)`:** agrupa para cuantificadores (`*`, `+`, `?`, `{m,n}`) o alternancia (`|`) **sin crear grupo capturado**.
  - **Efecto crítico en `re.findall()`:**
    - Sin grupos de captura (`r'(?:\+\d{1,3}\s)?\d{3}-\d{3}-\d{4}'`): `findall` devuelve el match completo (`['+54 011-555-1234']`).
    - Con 1 grupo de captura (`r'(\+\d{1,3}\s)?\d{3}-\d{3}-\d{4}'`): `findall` devuelve **solo** el grupo capturado (`['+54 ']`, `['']`).
    - Con 2+ grupos de captura: `findall` devuelve lista de tuplas.
  - **Efecto en `re.split()`:** si el patrón tiene paréntesis de captura (`r"(\d+)"`), los separadores también se incluyen en la lista resultante.

---

## 4. Sustituciones con `re.sub()`

- Reemplazo directo: `re.sub(r"\d{2}", "#", texto)`, `re.sub(r"\d", "#", texto, count=1)`.
- Reemplazo con referencias a grupos (`\1`, `\2`):
  ```python
  re.sub(r"(\d)\.(\d{3})", r"\1,\2", texto)
  ```
- **Trampa del notebook:** en el reemplazo de `re.sub`, **no se puede usar `\0`** para referirse a toda la coincidencia.

---

## 5. Modificadores (Flags)

Se pasan como argumento o en `re.compile(..., flags)` y se combinan con `|`:
- `re.IGNORECASE`: ignora mayúsculas/minúsculas.
- `re.VERBOSE`: ignora espacios y permite comentarios `#` dentro de regex multilínea.
- `re.MULTILINE`: `^` y `$` coinciden con inicio/fin de cada línea.
- `re.DOTALL`: `.` también coincide con saltos de línea `\n`.

```python
patron = re.compile(r"""
    (\d)      # Un dígito
    \.        # El punto literal
    (\d{3})   # Tres dígitos
""", re.IGNORECASE | re.VERBOSE)
```

---

## 6. Lookarounds (Aserciones de Ancho Cero)

Verifican una condición antes o después de la posición actual **sin consumir caracteres** del texto:
- `(?=...)` — **Lookahead positivo:** seguido de `...` (ej. `r"contrabando(?=,)"`).
- `(?!...)` — **Lookahead negativo:** NO seguido de `...` (ej. `r"Juan(?!\sLópez)"`).
- `(?<=...)` — **Lookbehind positivo:** precedido por `...` (ej. `r"(?<=precio: )\d+"`).
- `(?<!...)` — **Lookbehind negativo:** NO precedido por `...` (ej. `r"(?<!USD )\b\d+\b"`).

**Restricción importante en `re` estándar de Python:** los *lookbehind* (`(?<=...)` y `(?<!...)`) deben tener **longitud fija** (no se permite `(?<=\d+)`). Los *lookahead* sí admiten longitud variable.

Ejemplo combinado del notebook (extraer entre corchetes e insertar comas de miles):
```python
re.findall(r"(?<=\[)\d+(?=\])", "El valor es [42] unidades y [100] kilos")
re.sub(r"(?<=\d)(?=(\d{3})+(?!\d))", ",", "1234567")  # "1,234,567"
```
