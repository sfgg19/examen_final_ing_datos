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


RANDOM_STATE = 42
TEST_SIZE = 0.2
CV_FOLDS = 5


def load_dataset() -> pl.DataFrame:
    iris = load_iris()
    data = {
        name: iris.data[:, idx]
        for idx, name in enumerate(iris.feature_names)
    }
    data["target"] = iris.target
    return pl.DataFrame(data).drop_nulls()


def split_data(df: pl.DataFrame) -> tuple:
    X = df.drop("target").to_numpy()
    y = df.get_column("target").to_numpy()
    return train_test_split(
        X,
        y,
        test_size=TEST_SIZE,
        random_state=RANDOM_STATE,
    )


def evaluate_baseline(X_train: np.ndarray, y_train: np.ndarray) -> dict:
    model = DecisionTreeClassifier(random_state=RANDOM_STATE)
    scores = cross_val_score(
        model,
        X_train,
        y_train,
        scoring="accuracy",
        cv=CV_FOLDS,
    )
    cv_results = cross_validate(
        model,
        X_train,
        y_train,
        scoring="accuracy",
        cv=CV_FOLDS,
        return_train_score=True,
    )
    return {
        "cv_scores": scores,
        "mean_accuracy": float(scores.mean()),
        "std_accuracy": float(scores.std()),
        "train_mean": float(cv_results["train_score"].mean()),
        "val_mean": float(cv_results["test_score"].mean()),
    }


def tune_model(
    X_train: np.ndarray,
    y_train: np.ndarray,
) -> DecisionTreeClassifier:
    param_grid = {
        "criterion": ["gini", "entropy"],
        "max_depth": [2, 3, 4, 5, None],
        "min_samples_split": [2, 4, 6, 8],
        "min_samples_leaf": [1, 2, 3],
    }

    grid_search = GridSearchCV(
        estimator=DecisionTreeClassifier(random_state=RANDOM_STATE),
        param_grid=param_grid,
        cv=CV_FOLDS,
        scoring="accuracy",
    )
    grid_search.fit(X_train, y_train)

    print("Best parameters:", grid_search.best_params_)
    print(f"Best CV score: {grid_search.best_score_:.4f}")
    return grid_search.best_estimator_


def evaluate_model(
    model: DecisionTreeClassifier,
    X_test: np.ndarray,
    y_test: np.ndarray,
) -> dict:
    y_pred = model.predict(X_test)
    return {
        "test_accuracy": float(accuracy_score(y_test, y_pred)),
        "confusion_matrix": confusion_matrix(y_test, y_pred),
        "predictions_df": pl.DataFrame(
            {"actual": y_test, "predicted": y_pred}
        ),
    }


def main() -> None:
    df = load_dataset()
    print("Dataset shape:", df.shape)
    print(
        df.select(pl.col("target").value_counts(sort=True)).unnest("target")
    )

    X_train, X_test, y_train, y_test = split_data(df)

    baseline = evaluate_baseline(X_train, y_train)
    print("\n--- Baseline (5-Fold CV) ---")
    print("CV accuracies:", baseline["cv_scores"])
    print(f"Mean accuracy: {baseline['mean_accuracy']:.4f}")
    print(f"Std accuracy:  {baseline['std_accuracy']:.4f}")
    print(
        f"Train vs Val:  {baseline['train_mean']:.4f} vs {baseline['val_mean']:.4f}"
    )

    print("\n--- Hyperparameter Tuning (GridSearchCV) ---")
    best_model = tune_model(X_train, y_train)

    results = evaluate_model(best_model, X_test, y_test)
    print("\n--- Final Test Evaluation ---")
    print(f"Test Accuracy: {results['test_accuracy']:.4f}")
    print("Confusion Matrix:")
    print(results["confusion_matrix"])


if __name__ == "__main__":
    main()
