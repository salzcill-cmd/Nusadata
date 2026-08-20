"""
NUSADATA Runtime — Friendly Error Handler

Modul ini menyediakan error handler yang mengubah error Python
menjadi error message ramah pengguna dalam Bahasa Indonesia.
"""

from __future__ import annotations

from typing import Any


# =============================================================================
# Friendly error messages
# =============================================================================

_ERROR_HELPERS: dict[type, dict[str, str]] = {
    KeyError: {
        "template": 'Kolom atau key "{key}" ga ditemukan.',
        "suggestion": "Coba cek ejaan nama kolomnya. Ketik data.kolom_semua() untuk lihat semua kolom.",
    },
    FileNotFoundError: {
        "template": 'File "{filename}" ga ditemukan.',
        "suggestion": "Cek path file-nya lagi ya. Pastikan file-nya ada di folder yang benar.",
    },
    ValueError: {
        "template": "Nilai tidak valid: {error}",
        "suggestion": "Cek tipe data yang kamu pakai. Pastikan sesuai dengan yang diharapkan.",
    },
    TypeError: {
        "template": "Tipe data salah: {error}",
        "suggestion": "Pastikan kamu pakai fungsi yang benar untuk tipe data tersebut.",
    },
    ImportError: {
        "template": "Library ga ketemu: {error}",
        "suggestion": "Jalankan: pip install {package} untuk install library yang dibutuhkan.",
    },
    IndexError: {
        "template": "Index out of range: {error}",
        "suggestion": "Pastikan index yang kamu pakai ada dalam range yang benar.",
    },
    AttributeError: {
        "template": "Properti atau method ga ada: {error}",
        "suggestion": "Cek nama method-nya. Mungkin yang kamu maksud beda ejaan?",
    },
    ZeroDivisionError: {
        "template": "Tidak bisa bagi dengan nol!",
        "suggestion": "Pastikan pembagi tidak bernilai 0 sebelum melakukan pembagian.",
    },
    SyntaxError: {
        "template": "Syntax error: {error}",
        "suggestion": "Cek penulisan kode kamu. Pastikan indentasi dan syntax-nya benar.",
    },
}


def get_friendly_error(error: Exception) -> str:
    """
    Generate error message ramah pengguna dari exception Python.

    Args:
        error: Exception yang terjadi

    Returns:
        String error yang sudah diformat dengan saran perbaikan
    """
    error_type = type(error)
    error_msg = str(error)

    # Check if we have a template for this error type
    for exc_type, template_info in _ERROR_HELPERS.items():
        if issubclass(error_type, exc_type):
            template = template_info["template"]
            suggestion = template_info["suggestion"]

            # Try to fill template with error details
            try:
                if error_type == KeyError:
                    key = error.args[0] if error.args else "unknown"
                    friendly = template.format(key=key)
                elif error_type == FileNotFoundError:
                    filename = error.args[0] if error.args else "unknown"
                    friendly = template.format(filename=filename)
                elif error_type == ImportError:
                    pkg = error_msg.split("'")[-2] if "'" in error_msg else "library"
                    friendly = template.format(error=error_msg)
                    suggestion = suggestion.format(package=pkg)
                else:
                    friendly = template.format(error=error_msg)
            except (IndexError, KeyError):
                friendly = f"{error_type.__name__}: {error_msg}"

            return (
                f"┌─────────────────────────────────────────────────────┐\n"
                f"│  ❌  {friendly:<52s}│\n"
                f"│                                                     │\n"
                f"│  💡 {suggestion:<52s}│\n"
                f"│                                                     │\n"
                f"│  📝 Tipe error: {error_type.__name__:<40s}│\n"
                f"└─────────────────────────────────────────────────────┘"
            )

    # Unknown error type — fallback
    return (
        f"┌─────────────────────────────────────────────────────┐\n"
        f"│  ❌  Error: {error_msg:<45s}│\n"
        f"│                                                     │\n"
        f"│  📝 Tipe error: {error_type.__name__:<40s}│\n"
        f"│  💡 Cek kode kamu lagi ya! 😊                       │\n"
        f"└─────────────────────────────────────────────────────┘"
    )


def nusadata_safe_exec(code: str, globals_dict: dict[str, Any] | None = None) -> tuple[bool, str]:
    """
    Eksekusi kode Python dengan error handling ramah pengguna.

    Args:
        code: Kode Python yang akan dieksekusi
        globals_dict: Global namespace untuk eksekusi

    Returns:
        Tuple (success: bool, message: str)
    """
    if globals_dict is None:
        globals_dict = {"__name__": "__main__"}

    try:
        exec(code, globals_dict)
        return True, ""
    except Exception as e:
        return False, get_friendly_error(e)
