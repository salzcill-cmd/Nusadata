"""
NUSADATA Statistics Engine

Modul ini menyediakan fungsi statistik berbasis SciPy/Statsmodels.
"""

from __future__ import annotations

from typing import Any

try:
    import pandas as pd
    from scipy import stats as scipy_stats
except ImportError:
    pd = None  # type: ignore
    scipy_stats = None  # type: ignore


class StatsEngine:
    """
    Engine untuk operasi statistik.

    Contoh:
        engine = StatsEngine()
        mean = engine.rata_rata(data["harga"])
        correlation = engine.hubungan(data["umur"], data["pendapatan"])
    """

    def rata_rata(self, data: Any) -> float:
        """Hitung rata-rata (mean)."""
        return float(data.mean())

    def tengah(self, data: Any) -> float:
        """Hitung median."""
        return float(data.median())

    def paling_banyak(self, data: Any) -> Any:
        """Hitung modus."""
        mode_result = data.mode()
        return mode_result.iloc[0] if len(mode_result) > 0 else None

    def sebaran(self, data: Any) -> float:
        """Hitung standard deviation."""
        return float(data.std())

    def penyebaran(self, data: Any) -> float:
        """Hitung variance."""
        return float(data.var())

    def terkecil(self, data: Any) -> float:
        """Hitung minimum."""
        return float(data.min())

    def terbesar(self, data: Any) -> float:
        """Hitung maximum."""
        return float(data.max())

    def jumlah(self, data: Any) -> float:
        """Hitung total (sum)."""
        return float(data.sum())

    def banyak(self, data: Any) -> int:
        """Hitung jumlah data (count)."""
        return int(data.count())

    def persentil(self, data: Any, k: int) -> float:
        """Hitung persentil ke-k."""
        return float(data.quantile(k / 100))

    def hubungan(self, x: Any, y: Any) -> float:
        """Hitung korelasi Pearson."""
        if scipy_stats is not None:
            corr, _ = scipy_stats.pearsonr(x, y)
            return float(corr)
        return float(x.corr(y))

    def kovariansi(self, x: Any, y: Any) -> float:
        """Hitung kovariansi."""
        if pd is not None:
            return float(pd.concat([x, y], axis=1).cov().iloc[0, 1])
        return 0.0

    def kemiringan(self, data: Any) -> float:
        """Hitung skewness."""
        if scipy_stats is not None:
            return float(scipy_stats.skew(data))
        return float(data.skew())

    def keruncingan(self, data: Any) -> float:
        """Hitung kurtosis."""
        if scipy_stats is not None:
            return float(scipy_stats.kurtosis(data))
        return float(data.kurtosis())

    def frekuensi(self, data: Any) -> dict[Any, int]:
        """Hitung frekuensi."""
        return data.value_counts().to_dict()

    def ringkasan(self, data: Any) -> dict[str, Any]:
        """Generate ringkasan statistik lengkap."""
        if pd is not None and hasattr(data, "describe"):
            desc = data.describe()
            return desc.to_dict()
        return {}
