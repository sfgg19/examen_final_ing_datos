import numpy as np
import polars as pl
from sklearn.datasets import load_iris
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import (
    GridSearchCV,
    cross_val_score,
    cross_validate,
    train_test_split,
)
from sklearn.tree import DecisionTreeClassifier


SEMILLA_ALEATORIA = 42
PROPORCION_PRUEBA = 0.2
PARTICIONES_CV = 5
NOMBRES_CARACTERISTICAS = [
    "largo_sepalo",
    "ancho_sepalo",
    "largo_petalo",
    "ancho_petalo",
]


def cargar_datos() -> pl.DataFrame:
    iris = load_iris()
    datos = {
        nombre: iris.data[:, indice]
        for indice, nombre in enumerate(NOMBRES_CARACTERISTICAS)
    }
    datos["objetivo"] = iris.target
    return pl.DataFrame(datos).drop_nulls()


def dividir_datos(df: pl.DataFrame) -> tuple:
    caracteristicas = df.drop("objetivo").to_numpy()
    objetivo = df.get_column("objetivo").to_numpy()
    return train_test_split(
        caracteristicas,
        objetivo,
        test_size=PROPORCION_PRUEBA,
        random_state=SEMILLA_ALEATORIA,
    )


def evaluar_linea_base(
    x_entrenamiento: np.ndarray,
    y_entrenamiento: np.ndarray,
) -> dict:
    modelo = DecisionTreeClassifier(random_state=SEMILLA_ALEATORIA)
    puntajes = cross_val_score(
        modelo,
        x_entrenamiento,
        y_entrenamiento,
        scoring="accuracy",
        cv=PARTICIONES_CV,
    )
    resultados_cv = cross_validate(
        modelo,
        x_entrenamiento,
        y_entrenamiento,
        scoring="accuracy",
        cv=PARTICIONES_CV,
        return_train_score=True,
    )
    return {
        "puntajes_cv": puntajes,
        "exactitud_media": float(puntajes.mean()),
        "desviacion_estandar": float(puntajes.std()),
        "promedio_entrenamiento": float(resultados_cv["train_score"].mean()),
        "promedio_validacion": float(resultados_cv["test_score"].mean()),
    }


def optimizar_modelo(
    x_entrenamiento: np.ndarray,
    y_entrenamiento: np.ndarray,
) -> DecisionTreeClassifier:
    rejilla_parametros = {
        "criterion": ["gini", "entropy"],
        "max_depth": [2, 3, 4, 5, None],
        "min_samples_split": [2, 4, 6, 8],
        "min_samples_leaf": [1, 2, 3],
    }

    busqueda_rejilla = GridSearchCV(
        estimator=DecisionTreeClassifier(random_state=SEMILLA_ALEATORIA),
        param_grid=rejilla_parametros,
        cv=PARTICIONES_CV,
        scoring="accuracy",
    )
    busqueda_rejilla.fit(x_entrenamiento, y_entrenamiento)

    print("Mejores parametros:", busqueda_rejilla.best_params_)
    print(f"Mejor puntaje CV: {busqueda_rejilla.best_score_:.4f}")
    return busqueda_rejilla.best_estimator_


def evaluar_modelo(
    modelo: DecisionTreeClassifier,
    x_prueba: np.ndarray,
    y_prueba: np.ndarray,
) -> dict:
    y_predicho = modelo.predict(x_prueba)
    return {
        "exactitud_prueba": float(accuracy_score(y_prueba, y_predicho)),
        "matriz_confusion": confusion_matrix(y_prueba, y_predicho),
        "tabla_predicciones": pl.DataFrame(
            {"real": y_prueba, "predicho": y_predicho}
        ),
    }


def main() -> None:
    df = cargar_datos()
    print("Dimensiones del DataFrame:", df.shape)
    print(
        df.select(pl.col("objetivo").value_counts(sort=True)).unnest(
            "objetivo"
        )
    )

    x_entrenamiento, x_prueba, y_entrenamiento, y_prueba = dividir_datos(df)

    linea_base = evaluar_linea_base(x_entrenamiento, y_entrenamiento)
    print("\n--- Linea Base (Validacion Cruzada 5-Fold) ---")
    print("Puntajes CV:", linea_base["puntajes_cv"])
    print(f"Exactitud media:     {linea_base['exactitud_media']:.4f}")
    print(f"Desviacion estandar: {linea_base['desviacion_estandar']:.4f}")
    print(
        f"Entrenamiento vs Validacion: "
        f"{linea_base['promedio_entrenamiento']:.4f} vs "
        f"{linea_base['promedio_validacion']:.4f}"
    )

    print("\n--- Optimizacion de Hiperparametros (GridSearchCV) ---")
    mejor_modelo = optimizar_modelo(x_entrenamiento, y_entrenamiento)

    resultados = evaluar_modelo(mejor_modelo, x_prueba, y_prueba)
    print("\n--- Evaluacion Final en Prueba ---")
    print(f"Exactitud en prueba: {resultados['exactitud_prueba']:.4f}")
    print("Matriz de confusion:")
    print(resultados["matriz_confusion"])


if __name__ == "__main__":
    main()
