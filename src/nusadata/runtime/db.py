"""
NUSADATA Database Connector

Modul ini menyediakan koneksi database universal
untuk MySQL, PostgreSQL, dan SQLite.
"""

from __future__ import annotations

from typing import Any

try:
    import pandas as pd
    from sqlalchemy import create_engine, text
except ImportError:
    pd = None  # type: ignore
    create_engine = None  # type: ignore
    text = None  # type: ignore


class DatabaseConnector:
    """
    Connector untuk database.

    Contoh:
        db = DatabaseConnector()
        db.sambung("mysql://user:pass@localhost/toko")
        data = db.tanya("SELECT * FROM produk")
        db.putus()
    """

    def __init__(self) -> None:
        self._engine = None
        self._connection = None

    def sambung(self, url: str) -> None:
        """
        Sambung ke database.

        URL formats:
            - mysql://user:password@host/database
            - postgresql://user:password@host/database
            - sqlite:///path/to/database.db
        """
        if create_engine is None:
            raise ImportError(
                "SQLAlchemy tidak terinstal. Jalankan: pip install nusadata[db]"
            )
        self._engine = create_engine(url)
        self._connection = self._engine.connect()

    def tanya(self, query: str) -> Any:
        """
        Jalankan query SQL dan return hasil sebagai DataFrame.

        Args:
            query: Query SQL

        Returns:
            pandas DataFrame
        """
        if self._engine is None:
            raise ConnectionError("Belum terhubung ke database. Gunakan sambung() dulu.")

        if pd is None:
            raise ImportError("Pandas tidak terinstal.")

        return pd.read_sql(text(query), self._engine)

    def tambah(self, tabel: str, data: dict[str, Any]) -> None:
        """Insert data ke tabel."""
        if self._engine is None:
            raise ConnectionError("Belum terhubung ke database.")

        columns = ", ".join(data.keys())
        placeholders = ", ".join([f":{k}" for k in data.keys()])
        query = f"INSERT INTO {tabel} ({columns}) VALUES ({placeholders})"

        with self._engine.connect() as conn:
            conn.execute(text(query), data)
            conn.commit()

    def update(self, tabel: str, data: dict[str, Any], kondisi: str) -> None:
        """Update data di tabel."""
        if self._engine is None:
            raise ConnectionError("Belum terhubung ke database.")

        set_clause = ", ".join([f"{k} = :{k}" for k in data.keys()])
        query = f"UPDATE {tabel} SET {set_clause} WHERE {kondisi}"

        with self._engine.connect() as conn:
            conn.execute(text(query), data)
            conn.commit()

    def hapus(self, tabel: str, kondisi: str) -> None:
        """Hapus data dari tabel."""
        if self._engine is None:
            raise ConnectionError("Belum terhubung ke database.")

        query = f"DELETE FROM {tabel} WHERE {kondisi}"

        with self._engine.connect() as conn:
            conn.execute(text(query))
            conn.commit()

    def putus(self) -> None:
        """Putuskan koneksi database."""
        if self._connection:
            self._connection.close()
            self._connection = None
        if self._engine:
            self._engine.dispose()
            self._engine = None

    def __enter__(self) -> DatabaseConnector:
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.putus()
