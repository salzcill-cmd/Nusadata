"""
NUSADATA Chart Engine

Modul ini menyediakan visualisasi data berbasis Matplotlib/Plotly/Seaborn.
"""

from __future__ import annotations

from typing import Any

try:
    import matplotlib.pyplot as plt
    import seaborn as sns
except ImportError:
    plt = None  # type: ignore
    sns = None  # type: ignore


class ChartEngine:
    """
    Engine untuk visualisasi data.

    Contoh:
        engine = ChartEngine()
        engine.bar(data["kategori"], data["total"], judul="Penjualan")
    """

    def __init__(self) -> None:
        if plt is None:
            raise ImportError(
                "Matplotlib tidak terinstal. Jalankan: pip install nusadata[viz]"
            )
        # Set style
        plt.style.use("seaborn-v0_8-whitegrid")

    def bar(
        self,
        x: Any,
        y: Any,
        judul: str = "",
        label_x: str = "",
        label_y: str = "",
        warna: list[str] | None = None,
        simpan: str | None = None,
    ) -> None:
        """Buat bar chart (batang)."""
        fig, ax = plt.subplots()
        if warna:
            ax.bar(x, y, color=warna)
        else:
            ax.bar(x, y)
        if judul:
            ax.set_title(judul)
        if label_x:
            ax.set_xlabel(label_x)
        if label_y:
            ax.set_ylabel(label_y)
        plt.xticks(rotation=45, ha="right")
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()

    def line(
        self,
        x: Any,
        y: Any,
        judul: str = "",
        label_x: str = "",
        label_y: str = "",
        warna: str = "b",
        simpan: str | None = None,
    ) -> None:
        """Buat line chart (garis)."""
        fig, ax = plt.subplots()
        ax.plot(x, y, color=warna)
        if judul:
            ax.set_title(judul)
        if label_x:
            ax.set_xlabel(label_x)
        if label_y:
            ax.set_ylabel(label_y)
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()

    def pie(
        self,
        labels: Any,
        values: Any,
        judul: str = "",
        simpan: str | None = None,
    ) -> None:
        """Buat pie chart (lingkaran)."""
        fig, ax = plt.subplots()
        ax.pie(values, labels=labels, autopct="%1.1f%%", startangle=90)
        if judul:
            ax.set_title(judul)
        ax.axis("equal")
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()

    def scatter(
        self,
        x: Any,
        y: Any,
        judul: str = "",
        label_x: str = "",
        label_y: str = "",
        simpan: str | None = None,
    ) -> None:
        """Buat scatter plot (titik)."""
        fig, ax = plt.subplots()
        ax.scatter(x, y)
        if judul:
            ax.set_title(judul)
        if label_x:
            ax.set_xlabel(label_x)
        if label_y:
            ax.set_ylabel(label_y)
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()

    def histogram(
        self,
        data: Any,
        judul: str = "",
        label_x: str = "",
        label_y: str = "",
        bins: int = 30,
        simpan: str | None = None,
    ) -> None:
        """Buat histogram."""
        fig, ax = plt.subplots()
        ax.hist(data, bins=bins)
        if judul:
            ax.set_title(judul)
        if label_x:
            ax.set_xlabel(label_x)
        if label_y:
            ax.set_ylabel(label_y)
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()

    def box(
        self,
        data: Any,
        judul: str = "",
        simpan: str | None = None,
    ) -> None:
        """Buat box plot (kotak)."""
        fig, ax = plt.subplots()
        if hasattr(data, "columns"):
            data.boxplot(ax=ax)
        else:
            ax.boxplot(data)
        if judul:
            ax.set_title(judul)
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()

    def heatmap(
        self,
        data: Any,
        judul: str = "",
        simpan: str | None = None,
    ) -> None:
        """Buat heatmap (panas)."""
        fig, ax = plt.subplots()
        if sns is not None:
            sns.heatmap(data, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
        else:
            im = ax.imshow(data, cmap="coolwarm")
            plt.colorbar(im)
        if judul:
            ax.set_title(judul)
        plt.tight_layout()
        if simpan:
            plt.savefig(simpan, dpi=150, bbox_inches="tight")
        plt.show()
