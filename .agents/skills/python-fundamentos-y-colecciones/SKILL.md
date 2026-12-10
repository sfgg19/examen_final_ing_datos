---
name: python-fundamentos-y-colecciones
description: Use Python fundamentals, Type Hints, iterables, sequences (list, tuple, str, range), slicing, unpacking, list comprehensions, dictionaries, Counter, sets, and Duck Typing strictly as taught in the course notebooks. Activate for any general Python logic, collection manipulation, or function typing in the exam.
---

# Python: Fundamentos, Secuencias, Diccionarios y Conjuntos

**Notebooks fuente:** `pythonIntro.ipynb`, `iterablesSecuencias.ipynb`, `secuenciasDEFINITIVO.ipynb`, `ejerciciosSecuencias.ipynb`, `noSecuencias.ipynb`.  
**Restricción de examen:** Utilizar únicamente los conceptos, operadores, métodos y patrones documentados en esta skill.

---

## 1. Fundamentos y Type Hints (`pythonIntro.ipynb`)

- **Bloques y `pass`:** Python define bloques por indentación; usar `pass` para bloques vacíos (bucles/funciones pendientes).
- **Operadores clave:**
  - `is` (identidad en memoria) vs `==` (igualdad de valor). Ej.: `[1] is [1]` es `False`; `list([3, 4, 5]) == [3, 4, 5]` es `True`, pero `list([3, 4, 5]) is [3, 4, 5]` es `False`.
  - `//` (división entera), `**` (potencia).
  - Operadores lógicos: `and`, `or`, `not`.
- **Cadenas y f-strings:** comillas simples `'...'`, dobles `"..."`, triples `"""..."""` y `f"Valor: {var}"`.
- **Type Hints (PEP 484):**
  - Python sigue siendo **dinámicamente tipado** (las pistas no se imponen en tiempo de ejecución; sirven para legibilidad, IDE y análisis estático como `mypy`).
  - Tipos simples: `str`, `int`, `float`, `bool`, `None`.
  - Colecciones (Python 3.9+): `list[int]`, `dict[str, int]`, `tuple[float, float]`, `set[str]`.
  - Tipos opcionales/múltiples (Python 3.10+): `def buscar_usuario(id: int) -> str | None:`.
  - Tipo comodín si es estrictamente necesario: `from typing import Any`.
  - Buenas prácticas del curso: tipar siempre **firmas de funciones** (parámetros y retorno); no es obligatorio tipar variables locales triviales (`x = 10`).

---

## 2. Iterables vs. Secuencias

- **Iterable:** cualquier objeto recorrible con `for` (`list`, `tuple`, `str`, `range`, `dict`, `set`).
- **Secuencia:** iterable **ordenado**, **indexable por entero** (desde `0` o negativos desde `-1`) y compatible con **slicing** `[inicio:fin:paso]`:
  - Mutables: `list`.
  - Inmutables: `tuple`, `str`, `range`.
- **No secuencias:** `dict` y `set` son iterables, pero NO se acceden por índice posicional ni soportan slicing (`d[0:2]` y `{1, 2}[0]` fallan).

---

## 3. Listas (`list`)

- **Creación:** `[1, '2', 3]` o `list(iterable)` (requiere un solo iterable; `list(1)` y `list(1, '2', 3)` lanzan `TypeError`).
- **Indexación:** `lista[0]`, `lista[-1]`, matrices `matriz[-1][-1]`, `len(lista)`.
- **Modificación y agregado:**
  - `lista[i] = nuevo_valor`
  - `lista.append(elem)` (agrega 1 elemento al final).
  - `lista.insert(idx, elem)` (inserta en posición).
  - `lista.extend(iterable)` (desempaqueta cualquier iterable; cuidado: `lista.extend('bmw')` agrega `'b'`, `'m'`, `'w'`).
- **Eliminación:**
  - `del lista[idx]` (por índice, no retorna valor).
  - `lista.remove(valor)` (primera coincidencia por valor).
  - `lista.pop(idx)` (elimina por índice y retorna el elemento).
  - `lista.clear()` (vacía la lista).
- **Búsqueda y copia:** `lista.index(valor)`, `lista.copy()` (copia superficial; diferente de aliasing `alias = lista` donde `alias is lista` es `True`).
- **Ordenamiento e inversión:**
  - `sorted(iterable, key=lambda s: len(s), reverse=True)` -> retorna **nueva lista** sin modificar la original.
  - `lista.sort()` -> ordena **in-place** (retorna `None`).
  - `lista.reverse()` -> invierte in-place; `reversed(lista)` -> retorna iterador (convertir con `list(reversed(lista))`).
- **Funciones incorporadas:** `min()`, `max()`, `sum()`, `len()`, `enumerate()`, `zip()`.

---

## 4. List Comprehensions

Sintaxis: `[ expresion for elem in iterable if predicado ]`

```python
[len(marca) for marca in marcas if len(marca) >= 4]
[(color, size) for color in colors for size in sizes]
[(x, y) for x in range(10) if x % 2 == 0 for y in range(10) if y % 3 == 0]
```

Para mantener legibilidad en expresiones largas, separar en varias líneas:
```python
[
    funcion(marca)
    for marca in marcas
    if es_algo(marca)
]
```

---

## 5. Tuplas (`tuple`), `range`, Unpacking y Operadores

- **Tuplas:** secuencia inmutable (`('la paz', 3600.0)`, `tuple(iterable)`, vacía `()` o `tuple()`).
  - **Tupla de 1 elemento:** exige coma `('hola',)` (sin coma `('hola')` es solo un `str`).
  - No admite mutación ni `.append()`; para ampliar se crea una nueva tupla con `+`.
- **`range`:** `range(stop)`, `range(start, stop)`, `range(start, stop, step)`. Límite superior abierto (no incluido). Paso negativo: `range(11, 2, -1)`.
- **Pertenencia (todo iterable):** `elem in col`, `elem not in col`.
- **Unpacking (`*`) y variable descartable (`_`):**
  - Exacto: `ciudad, altura = ('la paz', 3600.0)`.
  - Múltiple con `*` (solo un `*` por asignación):
    - `*head, b, c, d = range(8)`
    - `timestamp, *lecturas, status = fila_csv`
    - `_, *rest = range(5)` / `*_, ultimo = range(5)`
  - En llamadas: `print(*('la paz', 3600.0), sep='|')`.
  - Materializar iterable: `list(range(3))`, `[*range(3)]`, `[v for v in range(3)]`.
- **Operadores `+` y `*` en secuencias:**
  - `+` solo concatena secuencias del **mismo tipo**: `[3] + [2]` funciona; `[3] + (2,)` o `[1, 2] + range(3)` lanzan `TypeError` (convertir primero con `list(...)` o `[*...]`).
  - `*` repite secuencia por entero: `[0, 1] * 3`, `3 * "Hola"`. No se puede multiplicar secuencia por secuencia.

---

## 6. Slicing y Zancadas (Strides)

- Sintaxis: `secuencia[inicio:fin:paso]` (`fin` no incluido). Copia completa: `lista[:]`.
- **Dirección y signo del paso:**
  - Paso positivo (`> 0`): recorre izquierda → derecha (`'bicycle'[2:5:1]`, `'bicycle'[-5:-2:1]`).
  - Paso negativo (`< 0`): recorre derecha → izquierda (`'bicycle'[4:1:-1]`). Si `inicio` está a la izquierda de `fin` con paso negativo (ej. `'bicycle'[1:4:-1]` o `[-6:-1:-2]`), devuelve secuencia vacía `''`.
- **Objeto `slice`:** `s = slice(None, None, 2)` equivale a `::2` (`secuencia[s]`).

---

## 7. Diccionarios (`dict`) y `collections.Counter`

- Pares `clave: valor`, preservan orden de inserción; claves **inmutables** (`int`, `str`, `tuple`).
- **Creación:** `{}`, `dict()`, `dict(nombre='Alice', edad=30)`, `dict(lista_de_pares)`, `dict(otro_dict)` (copia superficial), `dict(zip(claves, valores))`.
- **Acceso:**
  - `d[clave]` -> lanza `KeyError` si no existe.
  - `d.get(clave)` -> retorna `None` si no existe.
  - `d.get(clave, valor_por_defecto)` -> acceso seguro con default.
- **Modificación y consulta:**
  - `d[k] = v`, `del d[k]`, `d.pop(k)`, `clave in d` (busca en **claves**, no en valores).
  - `d.setdefault(clave, valor)` -> si la clave no existe la inserta y la retorna; si existe retorna el valor actual.
  - Unión (Python 3.9+): `d1 | d2` (nuevo dict; gana el de la derecha) y `d1 |= d2` (modifica `d1` in-place).
- **Recorrido:** `d.items()` (`for k, v in d.items():`), `d.keys()` (o `for k in d:`), `d.values()`.
- **Unpacking (`**`):**
  - Fusión: `{'a': 0, **{'x': 1}, 'y': 2}`.
  - Argumentos nombrados: `saludo(**{"nombre": "John", "apellido": "Doe"})`.
- **Frecuencias con `Counter`:**
  ```python
  from collections import Counter
  ct = Counter('abracadabra')
  Counter([1, 3, 4, 1, 0, 4])
  ```

---

## 8. Conjuntos (`set`)

- No preservan orden, no permiten duplicados, no son indexables.
- **Creación:** `{1, 2, 3}`, `set()` (conjunto vacío; `{}` crea un `dict`), `set(iterable)`.
- **Operaciones (retornan nuevo conjunto; los métodos aceptan cualquier iterable, los operadores exigen `set`):**
  - Unión: `a | b` o `a.union(iterable)`
  - Intersección: `a & b` o `a.intersection(iterable)`
  - Diferencia: `a - b` o `a.difference(iterable)`
  - Diferencia simétrica: `a ^ b` o `a.symmetric_difference(iterable)`
- **Modificación in-place:**
  - `a.update(it)`, `a.intersection_update(it)`, `a.difference_update(it)`, `a.symmetric_difference_update(it)`.
  - `a.add(x)`, `a.remove(x)` (lanza `KeyError` si no existe), `a.discard(x)` (NO lanza error si no existe), `a.pop()`, `a.clear()`.

---

## 9. Duck Typing

- El comportamiento de un objeto se define por los protocolos que implementa (`__iter__`, `__contains__`, indexación), no solo por su clase formal.
- Aplicación directa en el curso: objetos de librerías como `bs4.element.ResultSet` (se comporta como secuencia) o `bs4.element.Tag` (se comporta como diccionario para atributos).
