"""
NUSADATA — Bahasa Pemrograman Data Nusantara
Data Kita, Bahasa Kita, Masa Depan Kita 🇮🇩

NUSADATA adalah bahasa pemrograman data berbasis Python yang ditulis
sepenuhnya dalam Bahasa Indonesia dengan gaya komunikasi Generasi Z.
"""

__version__ = "5.0.0"
__author__ = "NUSADATA Team"
__license__ = "MIT"
__url__ = "https://nusadata.dev"

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser
from nusadata.codegen import CodeGenerator

__all__ = [
    "NusaLexer",
    "NusaParser",
    "CodeGenerator",
    "__version__",
]
