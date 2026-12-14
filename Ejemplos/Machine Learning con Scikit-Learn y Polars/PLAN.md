1. Objetivo

Cargar y explorar el conjunto de datos Iris en un DataFrame, entrenar un
arbol de decision para clasificar la especie de cada flor midiendo primero
una linea base para detectar varianza o sobreajuste, optimizar sus
hiperparametros y evaluar el modelo final con datos de prueba nunca vistos.


2. Requerimientos

- Cargar los datos de las flores en una tabla estructurada con sus 4
  caracteristicas numericas y la columna objetivo, verificando que no haya
  valores nulos ni clases desbalanceadas.
- Dividir los datos de forma reproducible en 80% para entrenamiento y 20%
  para prueba.
- Entrenar un modelo base sin ajustes y evaluarlo con validacion cruzada de
  5 particiones comparando rendimiento de entrenamiento y validacion, ademas
  de su media y desviacion estandar.
- Buscar la mejor combinacion de parametros (criterio de division,
  profundidad maxima, minimo de muestras para dividir y minimo de muestras
  por hoja) usando validacion cruzada sobre el conjunto de entrenamiento.
- Evaluar el mejor modelo encontrado sobre el conjunto de prueba nunca visto.
- Mostrar por consola la distribucion de clases, resultados de la linea base,
  mejores parametros encontrados, exactitud en prueba y matriz de confusion.


3. Entradas

Fuente:
Conjunto de datos clasico Iris (incluido en el entorno)

Formato:
Tabla numerica de caracteristicas y etiquetas

Campos relevantes:
- Caracteristicas (4 variables numericas): largo y ancho del sepalo, largo y
  ancho del petalo
- Variable objetivo (3 clases): 0 (Setosa), 1 (Versicolor), 2 (Virginica)


4. Salida esperada

Reporte impreso por consola con:
- Dimensiones del DataFrame y conteo de muestras por clase
- Exactitud media y desviacion estandar de la linea base en validacion cruzada
- Comparacion de puntaje en entrenamiento vs validacion para revisar sobreajuste
- Mejores parametros encontrados y mejor puntaje de validacion cruzada
- Exactitud final sobre el conjunto de prueba
- Matriz de confusion de 3x3 sobre el conjunto de prueba


5. Plan de implementacion

1. cargar_datos() -> pl.DataFrame
2. dividir_datos(df: pl.DataFrame) -> tuple
3. evaluar_linea_base(x_entrenamiento: np.ndarray, y_entrenamiento: np.ndarray) -> dict
4. optimizar_modelo(x_entrenamiento: np.ndarray, y_entrenamiento: np.ndarray) -> DecisionTreeClassifier
5. evaluar_modelo(modelo: DecisionTreeClassifier, x_prueba: np.ndarray, y_prueba: np.ndarray) -> dict
6. main() -> None
