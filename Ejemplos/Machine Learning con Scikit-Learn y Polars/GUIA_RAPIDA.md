# Guía Rápida (Defensa Oral) — Machine Learning con Scikit-Learn y Polars

## 1. Flujo general
`Dataset Iris` → carga y verificación en `Polars` → partición 80/20 reproducible → línea base con validación cruzada 5-Fold → búsqueda de hiperparámetros con `GridSearchCV` → evaluación final en prueba con exactitud y matriz de confusión.

---

## 2. Qué hace internamente cada función

1. **`cargar_datos() -> pl.DataFrame`**
   - Carga el dataset clásico con `load_iris()`.
   - Construye un diccionario mapeando cada una de las 4 columnas numéricas (`largo_sepalo`, `ancho_sepalo`, `largo_petalo`, `ancho_petalo`) a sus datos y agrega la columna `objetivo`.
   - Convierte el diccionario en un `pl.DataFrame` y aplica `.drop_nulls()` para garantizar ausencia de valores faltantes.

2. **`dividir_datos(df: pl.DataFrame) -> tuple`**
   - Separa las características usando `df.drop("objetivo").to_numpy()` y la variable objetivo usando `df.get_column("objetivo").to_numpy()`.
   - Ejecuta `train_test_split(..., test_size=0.2, random_state=42)` para reservar el 20% de datos nunca vistos de manera 100% reproducible.

3. **`evaluar_linea_base(x_entrenamiento: np.ndarray, y_entrenamiento: np.ndarray) -> dict`**
   - Instancia un `DecisionTreeClassifier(random_state=42)` sin limitar profundidad.
   - Aplica `cross_val_score(..., scoring="accuracy", cv=5)` para medir los 5 puntajes de validación, su media (`exactitud_media`) y su dispersión (`desviacion_estandar`).
   - Aplica `cross_validate(..., return_train_score=True)` para comparar el rendimiento en entrenamiento (`1.0000`, típico de árbol sin límite) frente a validación (`0.9417`) y detectar posible sobreajuste.

4. **`optimizar_modelo(x_entrenamiento: np.ndarray, y_entrenamiento: np.ndarray) -> DecisionTreeClassifier`**
   - Define `rejilla_parametros` con combinaciones de `criterion` (`gini`/`entropy`), `max_depth`, `min_samples_split` y `min_samples_leaf`.
   - Ejecuta `GridSearchCV` con validación cruzada de 5 particiones exclusivamente sobre los datos de entrenamiento (`fit(x_entrenamiento, y_entrenamiento)`), evitando fuga de datos (*data leakage*) con el conjunto de prueba.
   - Imprime los mejores parámetros y el mejor puntaje CV, y devuelve el mejor modelo ya entrenado (`busqueda_rejilla.best_estimator_`).

5. **`evaluar_modelo(modelo: DecisionTreeClassifier, x_prueba: np.ndarray, y_prueba: np.ndarray) -> dict`**
   - Predice las clases sobre `x_prueba` con `modelo.predict(x_prueba)`.
   - Calcula `accuracy_score` y `confusion_matrix`, y guarda también una tabla `pl.DataFrame` (`real` vs `predicho`) para inspección directa.

6. **`main() -> None`**
   - Carga el DataFrame, verifica balance de clases con `value_counts(sort=True).unnest("objetivo")` (50 muestras por clase), ejecuta las fases de partición, línea base, optimización y evaluación final, e imprime el reporte.

---

## 3. Puntos clave para defender al docente
- **Por qué `random_state=42`:** garantiza reproducibilidad exacta en el split y el entrenamiento del árbol.
- **Varianza moderada en línea base:** `std ≈ 0.0565` (5.6%, dentro del rango moderado 5–10% visto en `04_06`), y `train=1.0` vs `val=0.9417` justifica regularizar con `max_depth` y `min_samples_leaf`.
- **`min_samples_split` vs `min_samples_leaf`:** `min_samples_split` controla si el nodo padre *intenta* dividirse; `min_samples_leaf` exige mínimo de muestras en cada hoja hija para *confirmar* el corte (si `min_samples_split < 2 * min_samples_leaf`, manda `min_samples_leaf`).
- **Separación estricta de `x_prueba`:** `GridSearchCV` nunca toca `x_prueba`; este conjunto solo se usa una vez al final.
