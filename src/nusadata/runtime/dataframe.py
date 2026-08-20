"""
NUSADATA DataFrame Engine

Modul ini menyediakan operasi DataFrame berbasis Pandas/Polars
untuk ekosistem NUSADATA.
"""

from __future__ import annotations

from typing import Any

try:
    import pandas as pd
except ImportError:
    pd = None  # type: ignore


class DataFrameEngine:
    """
    Engine untuk operasi DataFrame.

    Menyediakan antarmuka yang konsisten untuk operasi data
    dalam ekosistem NUSADATA.

    Contoh:
        engine = DataFrameEngine()
        data = engine.read_csv("penjualan.csv")
        info = engine.get_info(data)
    """

    def __init__(self) -> None:
        if pd is None:
            raise ImportError(
                "Pandas tidak terinstal. Jalankan: pip install nusadata[data]"
            )

    def read_csv(self, filepath: str, **options: Any) -> pd.DataFrame:
        """Baca file CSV."""
        return pd.read_csv(filepath, **options)

    def read_excel(self, filepath: str, **options: Any) -> pd.DataFrame:
        """Baca file Excel."""
        return pd.read_excel(filepath, **options)

    def read_json(self, filepath: str, **options: Any) -> pd.DataFrame:
        """Baca file JSON."""
        return pd.read_json(filepath, **options)

    def get_info(self, data: pd.DataFrame) -> dict[str, Any]:
        """Dapatkan informasi tentang data."""
        return {
            "jumlah_baris": len(data),
            "jumlah_kolom": len(data.columns),
            "kolom": list(data.columns),
            "tipe_data": data.dtypes.to_dict(),
            "ringkasan": data.describe().to_dict(),
        }

    def get_head(self, data: pd.DataFrame, n: int = 5) -> pd.DataFrame:
        """Tampilkan n baris pertama."""
        return data.head(n)

    def filter_data(
        self,
        data: pd.DataFrame,
        column: str,
        operator: str,
        value: Any,
    ) -> pd.DataFrame:
        """Filter data berdasarkan kondisi."""
        op_map = {
            "==": lambda df, col, val: df[df[col] == val],
            "!=": lambda df, col, val: df[df[col] != val],
            ">": lambda df, col, val: df[df[col] > val],
            "<": lambda df, col, val: df[df[col] < val],
            ">=": lambda df, col, val: df[df[col] >= val],
            "<=": lambda df, col, val: df[df[col] <= val],
        }

        filter_fn = op_map.get(operator)
        if filter_fn is None:
            raise ValueError(f"Operator tidak valid: {operator}")

        return filter_fn(data, column, value)

    def sort_data(
        self,
        data: pd.DataFrame,
        column: str,
        ascending: bool = True,
    ) -> pd.DataFrame:
        """Urutkan data."""
        return data.sort_values(by=column, ascending=ascending)

    def group_data(
        self,
        data: pd.DataFrame,
        column: str,
        aggfunc: str = "count",
    ) -> pd.DataFrame:
        """Kelompokkan data."""
        return data.groupby(column).agg(aggfunc)

    def get_column_stats(self, data: pd.DataFrame, column: str) -> dict[str, Any]:
        """Dapatkan statistik kolom."""
        col = data[column]
        return {
            "rata_rata": float(col.mean()) if pd.api.types.is_numeric_dtype(col) else None,
            "tengah": float(col.median()) if pd.api.types.is_numeric_dtype(col) else None,
            "terkecil": float(col.min()) if pd.api.types.is_numeric_dtype(col) else None,
            "terbesar": float(col.max()) if pd.api.types.is_numeric_dtype(col) else None,
            "jumlah": float(col.sum()) if pd.api.types.is_numeric_dtype(col) else None,
            "banyak": int(col.count()),
            "sebaran": float(col.std()) if pd.api.types.is_numeric_dtype(col) else None,
        }

    def export_csv(self, data: pd.DataFrame, filepath: str, **options: Any) -> None:
        """Export data ke CSV."""
        data.to_csv(filepath, index=options.get("index", False), **options)

    def export_excel(self, data: pd.DataFrame, filepath: str, **options: Any) -> None:
        """Export data ke Excel."""
        data.to_excel(filepath, index=options.get("index", False), **options)

    def export_json(self, data: pd.DataFrame, filepath: str, **options: Any) -> None:
        """Export data ke JSON."""
        data.to_json(filepath, **options)
