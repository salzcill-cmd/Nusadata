"""
NUSADATA Cleaning Engine

Modul ini menyediakan operasi data cleaning.
"""

from __future__ import annotations

from typing import Any

try:
    import pandas as pd
except ImportError:
    pd = None  # type: ignore


class CleaningEngine:
    """
    Engine untuk data cleaning.

    Contoh:
        engine = CleaningEngine()
        bersih = engine.bersihin_kosong(data)
        bersih = engine.buang_duplikat(data)
    """

    def bersihin_kosong(self, data: Any) -> Any:
        """Hapus baris dengan missing values."""
        return data.dropna()

    def isi_kosong_rata_rata(self, data: Any) -> Any:
        """Isi missing values dengan mean."""
        return data.fillna(data.mean(numeric_only=True))

    def isi_kosong_tengah(self, data: Any) -> Any:
        """Isi missing values dengan median."""
        return data.fillna(data.median(numeric_only=True))

    def isi_kosong_paling_banyak(self, data: Any) -> Any:
        """Isi missing values dengan modus."""
        mode_vals = data.mode()
        if len(mode_vals) > 0:
            return data.fillna(mode_vals.iloc[0])
        return data

    def isi_kosong_dengan_nilai(self, data: Any, value: Any) -> Any:
        """Isi missing values dengan nilai spesifik."""
        return data.fillna(value)

    def isi_kosong_depan(self, data: Any) -> Any:
        """Isi missing values dengan forward fill."""
        return data.ffill()

    def isi_kosong_belakang(self, data: Any) -> Any:
        """Isi missing values dengan backward fill."""
        return data.bfill()

    def buang_duplikat(self, data: Any, subset: list[str] | None = None) -> Any:
        """Hapus baris duplikat."""
        return data.drop_duplicates(subset=subset)

    def tandai_duplikat(self, data: Any) -> Any:
        """Tandai baris duplikat."""
        data["_duplikat"] = data.duplicated()
        return data

    def ganti_nama(self, data: Any, nama_map: dict[str, str]) -> Any:
        """Ganti nama kolom."""
        return data.rename(columns=nama_map)

    def buang_kolom(self, data: Any, kolom: list[str]) -> Any:
        """Hapus kolom tertentu."""
        return data.drop(columns=kolom)

    def ambil_kolom(self, data: Any, kolom: list[str]) -> Any:
        """Ambil kolom tertentu."""
        return data[kolom]

    def ganti_tipe(self, data: Any, kolom: str, tipe: str) -> Any:
        """Ubah tipe data kolom."""
        tipe_map = {
            "angka": "int64",
            "desimal": "float64",
            "teks": "object",
            "tanggal": "datetime64[ns]",
        }
        pandas_tipe = tipe_map.get(tipe, tipe)
        data[kolom] = data[kolom].astype(pandas_tipe)
        return data

    def cari_outlier_iqr(self, data: Any, kolom: str) -> Any:
        """Deteksi outlier dengan IQR."""
        Q1 = data[kolom].quantile(0.25)
        Q3 = data[kolom].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        return data[(data[kolom] < lower) | (data[kolom] > upper)]

    def cari_outlier_zscore(self, data: Any, kolom: str, threshold: float = 3.0) -> Any:
        """Deteksi outlier dengan Z-score."""
        from scipy import stats
        z_scores = stats.zscore(data[kolom].dropna())
        return data[abs(z_scores) > threshold]

    def buang_outlier(self, data: Any, kolom: str) -> Any:
        """Hapus outlier berdasarkan IQR."""
        Q1 = data[kolom].quantile(0.25)
        Q3 = data[kolom].quantile(0.75)
        IQR = Q3 - Q1
        lower = Q1 - 1.5 * IQR
        upper = Q3 + 1.5 * IQR
        return data[(data[kolom] >= lower) & (data[kolom] <= upper)]

    def kualitas(self, data: Any) -> dict[str, Any]:
        """Ringkasan kualitas data."""
        return {
            "jumlah_baris": len(data),
            "jumlah_kolom": len(data.columns),
            "missing_values": data.isnull().sum().to_dict(),
            "total_missing": int(data.isnull().sum().sum()),
            "duplikat": int(data.duplicated().sum()),
            "tipe_data": data.dtypes.astype(str).to_dict(),
        }
