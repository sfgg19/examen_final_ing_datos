---
name: machine-learning-y-arboles
description: Apply introductory Machine Learning, Data Maturity (Gartner), CRISP-DM, Bias-Variance tradeoff, Entropy/Information Gain calculation, and Scikit-learn DecisionTreeClassifier workflow (`train_test_split`, `cross_val_score`, `cross_validate`, `GridSearchCV`, `confusion_matrix`, `accuracy_score`, `precision_score`, `recall_score`, `f1_score`) strictly as taught in notebooks `04_00` through `04_06`. Activate whenever solving ML classification, entropy/information gain, model evaluation, or hyperparameter tuning problems.
---

# Machine Learning Básico y Árboles de Decisión (`04_00` – `04_06`)

**Notebooks fuente:** `04_00_modeloMadurez.ipynb`, `04_01_machineLearning.ipynb`, `04_02_árboles_de_decisión.ipynb`, `04_03_ejercicio_ganancia_información.ipynb`, `04_04_varianza_y_sesgo.ipynb`, `04_06_arboles_de_decision_python.ipynb`.  
**Restricción de examen:** Utilizar únicamente los conceptos, fórmulas, métricas y clases de `scikit-learn` documentados en esta skill. No introducir modelos avanzados ni librerías fuera del temario.

---

## 1. Marcos Analíticos (`04_00_modeloMadurez.ipynb`)

- **Modelo de Madurez de Gartner (4 niveles):**
  1. **Descriptivo** (*¿qué pasó?*): reportes, cuadros de mando, sistemas operativos.
  2. **Diagnóstico** (*¿por qué pasó?*): DataMarts, Data Warehouse, ETLs, OLAP.
  3. **Predictivo** (*¿qué pasará?*): modelos de IA/ML, CRISP-DM.
  4. **Prescriptivo** (*¿qué debemos hacer?*): optimización, simulaciones, automatización (BPM).
- **CRISP-DM (6 fases iterativas):** Comprensión empresarial → Comprensión de los datos → Preparación de los datos → Modelado → Evaluación → Despliegue.

---

## 2. Fundamentos de ML y Métricas de Clasificación (`04_01_machineLearning.ipynb`)

- **Jerarquía:** IA ⊃ Machine Learning (aprende patrones desde datos sin reglas explícitas) ⊃ Aprendizaje Supervisado (datos etiquetados: variables independientes/*features* `X` y variable objetivo/*target* `y`).
- **Definición de Tom Mitchell:** mejora su desempeño **P** en una tarea **T** mediante la experiencia **E**.
- **Reglas vs. Aprendizaje Supervisado:** los sistemas basados en reglas (`if-then`) son transparentes pero rígidos y no aprenden; el ML supervisado generaliza a casos nuevos pero requiere datos etiquetados y puede sobreajustar.
- **Clasificación** (salida discreta/categoría) vs. **Regresión** (salida continua).
- **Métricas de clasificación:**
  - **Accuracy (Exactitud):** proporción de predicciones correctas sobre el total.
  - **Precisión (`precision`):** proporción de predicciones positivas que fueron correctas → **a mayor precisión, menos falsos positivos**.
  - **Recall / Exhaustividad (`recall`):** proporción de positivos reales detectados correctamente → **a mayor recall, menos falsos negativos** (clave en detección de enfermedades o incendios, donde fallar un positivo real es crítico).
  - **F1 (`f1`):** media armónica entre precisión y recall.

---

## 3. Entropía y Ganancia de Información (`04_02` y `04_03`)

En un árbol de decisión, cada nodo interno prueba un atributo, las ramas representan sus valores y las hojas devuelven la clase. Se elige primero el atributo con **mayor ganancia de información** (el que mejor separa las clases para obtener ramas cortas).

```python
import math

def cantidad_info(*ps: float) -> float:
    return sum([-p * (0 if p == 0 else math.log2(p)) for p in ps])
```

- **Entropía inicial del dataset:** `info_inicial = cantidad_info(p_pos, p_neg)` (ej. `cantidad_info(6/12, 6/12)` = `1.0` bit; si una clase es pura `(1, 0)`, entropía = `0.0`).
- **Entropía esperada tras dividir por atributo $A$:** suma ponderada de `cantidad_info(...)` de cada subconjunto por su proporción `(n_subconjunto / n_total)`:
  ```python
  info_atributo = (
      (7 / 12) * cantidad_info(5 / 7, 2 / 7)
      + (5 / 12) * cantidad_info(1 / 5, 4 / 5)
  )
  ganancia = info_inicial - info_atributo
  ```
- **Regla de decisión:** elegir el atributo que maximiza `ganancia = info_inicial - info_atributo`.

---

## 4. Sesgo, Varianza, Subajuste y Sobreajuste (`04_04_varianza_y_sesgo.ipynb`)

| Combinación | Descripción | Resultado | Soluciones típicas |
|---|---|---|---|
| **Sesgo alto, Varianza baja** | Modelo demasiado simple/rígido; suposiciones erróneas | **Subajuste (Underfitting)** | Aumentar complejidad/profundidad, añadir features, reducir regularización, limpiar ruido. |
| **Sesgo bajo, Varianza alta** | Modelo demasiado complejo; memoriza ruido de entrenamiento (ej. árbol muy profundo) | **Sobreajuste (Overfitting)** | Limitar `max_depth`, aumentar `min_samples_leaf`/`min_samples_split`, usar validación cruzada, más datos, eliminar features irrelevantes. |
| **Sesgo bajo, Varianza baja** | Equilibrio adecuado | **Buena generalización** | Objetivo ideal. |

---

## 5. Flujo Completo en Python con `scikit-learn` (`04_06_arboles_de_decision_python.ipynb`)

```python
from sklearn.datasets import load_iris
from sklearn.model_selection import (
    train_test_split,
    cross_val_score,
    cross_validate,
    GridSearchCV,
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import (
    confusion_matrix,
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)
```

### Paso 1 — División Train / Test reproducible
```python
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)
```
- `random_state` fija la semilla aleatoria para reproducibilidad.
- `test_size=0.2` reserva 20% para evaluación final en datos nunca vistos.

### Paso 2 — Línea base y Validación Cruzada (K-Fold)
```python
model = DecisionTreeClassifier(random_state=42)
scores = cross_val_score(model, X_train, y_train, scoring="accuracy", cv=5)
print("Mean accuracy:", scores.mean(), "Std:", scores.std())

# Para diagnosticar sobreajuste (comparando train_score vs test_score):
res = cross_validate(model, X_train, y_train, scoring="accuracy", cv=5, return_train_score=True)
print(res["train_score"].mean(), res["test_score"].mean())
```
- **Regla práctica de estabilidad (`scores.std()`):** < 2–3% varianza baja (estable); 5–10% moderada; > 10–15% de la media indica alta varianza / sobreajuste.
- Valores comunes de `scoring`: `'accuracy'`, `'precision'`, `'recall'`, `'f1'`.

### Paso 3 — Hiperparámetros de `DecisionTreeClassifier` y `GridSearchCV`
- `criterion`: `'gini'` o `'entropy'`.
- `max_depth` (`None` por defecto): profundidad máxima; limitarla reduce varianza.
- `min_samples_split` (`2` por defecto): mínimo de muestras en el nodo **padre** para *intentar* dividirlo.
- `min_samples_leaf` (`1` por defecto): mínimo de muestras en cada nodo **hoja hijo** para *confirmar* la división.
  - **Relación clave:** si `min_samples_split < 2 * min_samples_leaf`, `min_samples_split` queda sin efecto porque `min_samples_leaf` tiene prioridad práctica (el padre necesita al menos el doble que cada hoja).

```python
param_grid = {
    "criterion": ["gini", "entropy"],
    "max_depth": [2, 3, 4, 5, None],
    "min_samples_split": [2, 4, 6, 8],
    "min_samples_leaf": [1, 2, 3],
}

grid_search = GridSearchCV(
    estimator=DecisionTreeClassifier(random_state=42),
    param_grid=param_grid,
    cv=5,
    scoring="accuracy",
    n_jobs=-1,
)
grid_search.fit(X_train, y_train)
print("Best parameters:", grid_search.best_params_)
print("Best CV score:", grid_search.best_score_)
```
- **Refinamiento de grilla:** aplicar *regla de los bordes* (si el mejor valor queda en un extremo, expandir en esa dirección) y *búsqueda gruesa a fina*.

### Paso 4 — Evaluación Final en Test
```python
best_model = grid_search.best_estimator_
y_pred = best_model.predict(X_test)

print("Test Accuracy:", accuracy_score(y_test, y_pred))
cm = confusion_matrix(y_test, y_pred)
# Importancia de variables: best_model.feature_importances_
```
*(Para gráficos de matriz de confusión, solo si el enunciado pide visualización: `sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')` con `matplotlib.pyplot`.)*
