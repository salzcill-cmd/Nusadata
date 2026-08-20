"""
NUSADATA Machine Learning Engine

Modul ini menyediakan wrapper untuk Scikit-learn/XGBoost
dengan antarmuka NUSADATA.
"""

from __future__ import annotations

from typing import Any

try:
    import pandas as pd
    from sklearn.model_selection import train_test_split
    from sklearn.metrics import (
        accuracy_score,
        precision_score,
        recall_score,
        f1_score,
        confusion_matrix,
        mean_squared_error,
        mean_absolute_error,
        r2_score,
    )
except ImportError:
    pd = None  # type: ignore
    train_test_split = None  # type: ignore


class MLEngine:
    """
    Engine untuk operasi Machine Learning.

    Contoh:
        engine = MLEngine()
        model = engine.create_classification_model("random_forest")
        model.fit(X_train, y_train)
        predictions = model.predict(X_test)
        accuracy = engine.accuracy(y_test, predictions)
    """

    # Model name mapping: NUSADATA name → sklearn class
    CLASSIFICATION_MODELS = {
        "regresi_logistik": "sklearn.linear_model.LogisticRegression",
        "pohon_keputusan": "sklearn.tree.DecisionTreeClassifier",
        "hutan_acak": "sklearn.ensemble.RandomForestClassifier",
        "tetangga_terdekat": "sklearn.neighbors.KNeighborsClassifier",
        "svm": "sklearn.svm.SVC",
        "naive_bayes": "sklearn.naive_bayes.GaussianNB",
        "xgboost": "xgboost.XGBClassifier",
    }

    REGRESSION_MODELS = {
        "linear": "sklearn.linear_model.LinearRegression",
        "polinomial": "sklearn.preprocessing.PolynomialFeatures",
        "ridge": "sklearn.linear_model.Ridge",
        "lasso": "sklearn.linear_model.Lasso",
    }

    CLUSTERING_MODELS = {
        "kmeans": "sklearn.cluster.KMeans",
        "dbscan": "sklearn.cluster.DBSCAN",
    }

    def create_classification_model(
        self, model_name: str, **params: Any
    ) -> Any:
        """Buat model klasifikasi."""
        if model_name not in self.CLASSIFICATION_MODELS:
            raise ValueError(
                f"Model tidak dikenali: {model_name}. "
                f"Pilihan: {list(self.CLASSIFICATION_MODELS.keys())}"
            )

        model_path = self.CLASSIFICATION_MODELS[model_name]
        module_path, class_name = model_path.rsplit(".", 1)

        import importlib
        module = importlib.import_module(module_path)
        model_class = getattr(module, class_name)

        return model_class(**params)

    def create_regression_model(
        self, model_name: str, **params: Any
    ) -> Any:
        """Buat model regresi."""
        if model_name not in self.REGRESSION_MODELS:
            raise ValueError(
                f"Model tidak dikenali: {model_name}. "
                f"Pilihan: {list(self.REGRESSION_MODELS.keys())}"
            )

        model_path = self.REGRESSION_MODELS[model_name]
        module_path, class_name = model_path.rsplit(".", 1)

        import importlib
        module = importlib.import_module(module_path)
        model_class = getattr(module, class_name)

        return model_class(**params)

    def create_clustering_model(
        self, model_name: str, **params: Any
    ) -> Any:
        """Buat model clustering."""
        if model_name not in self.CLUSTERING_MODELS:
            raise ValueError(
                f"Model tidak dikenali: {model_name}. "
                f"Pilihan: {list(self.CLUSTERING_MODELS.keys())}"
            )

        model_path = self.CLUSTERING_MODELS[model_name]
        module_path, class_name = model_path.rsplit(".", 1)

        import importlib
        module = importlib.import_module(module_path)
        model_class = getattr(module, class_name)

        return model_class(**params)

    def split_data(
        self,
        data: pd.DataFrame,
        target: str,
        ratio: float = 0.8,
        random_state: int = 42,
    ) -> tuple[Any, Any, Any, Any]:
        """Split data menjadi training dan test set."""
        X = data.drop(columns=[target])
        y = data[target]

        if train_test_split is None:
            raise ImportError("scikit-learn tidak terinstal")

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=1 - ratio, random_state=random_state
        )
        return X_train, X_test, y_train, y_test

    def accuracy(self, y_true: Any, y_pred: Any) -> float:
        """Hitung akurasi."""
        return float(accuracy_score(y_true, y_pred))

    def precision(self, y_true: Any, y_pred: Any, average: str = "weighted") -> float:
        """Hitung presisi."""
        return float(precision_score(y_true, y_pred, average=average, zero_division=0))

    def recall(self, y_true: Any, y_pred: Any, average: str = "weighted") -> float:
        """Hitung recall."""
        return float(recall_score(y_true, y_pred, average=average, zero_division=0))

    def f1(self, y_true: Any, y_pred: Any, average: str = "weighted") -> float:
        """Hitung F1 score."""
        return float(f1_score(y_true, y_pred, average=average, zero_division=0))

    def confusion(self, y_true: Any, y_pred: Any) -> Any:
        """Hitung confusion matrix."""
        return confusion_matrix(y_true, y_pred)

    def mse(self, y_true: Any, y_pred: Any) -> float:
        """Hitung Mean Squared Error."""
        return float(mean_squared_error(y_true, y_pred))

    def rmse(self, y_true: Any, y_pred: Any) -> float:
        """Hitung Root Mean Squared Error."""
        return float(mean_squared_error(y_true, y_pred, squared=False))

    def mae(self, y_true: Any, y_pred: Any) -> float:
        """Hitung Mean Absolute Error."""
        return float(mean_absolute_error(y_true, y_pred))

    def r2(self, y_true: Any, y_pred: Any) -> float:
        """Hitung R-squared score."""
        return float(r2_score(y_true, y_pred))
