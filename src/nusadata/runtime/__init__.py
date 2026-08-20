"""
NUSADATA Runtime Engine

Modul ini menyediakan runtime environment untuk menjalankan
hasil transpilasi NUSADATA.

Engines:
    - DataFrameEngine: Operasi DataFrame
    - StatsEngine: Statistik
    - ChartEngine: Visualisasi
    - MLEngine: Machine Learning
    - CleaningEngine: Data Cleaning
    - DatabaseConnector: Database

Error Handling:
    - get_friendly_error: Error message ramah pengguna
    - nusadata_safe_exec: Eksekusi kode dengan error handling
"""

from nusadata.runtime.dataframe import DataFrameEngine
from nusadata.runtime.stats import StatsEngine
from nusadata.runtime.chart import ChartEngine
from nusadata.runtime.ml import MLEngine
from nusadata.runtime.clean import CleaningEngine
from nusadata.runtime.db import DatabaseConnector
from nusadata.runtime.handler import get_friendly_error, nusadata_safe_exec

__all__ = [
    "DataFrameEngine",
    "StatsEngine",
    "ChartEngine",
    "MLEngine",
    "CleaningEngine",
    "DatabaseConnector",
    "get_friendly_error",
    "nusadata_safe_exec",
]
