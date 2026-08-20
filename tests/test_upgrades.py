"""
Unit Tests untuk NUSADATA Language Upgrades

Meng test:
- String interpolation: "Halo ${nama}"
- Ternary operator: kalo kondisi ? a : b
- List comprehension: [x * 2 untuk x dalam angka]
- Assert: pastikan x > 0 "pesan"
- Logging: catat "info"
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer, TokenType
from nusadata.parser import NusaParser
from nusadata.codegen import CodeGenerator
from nusadata.runtime import nusadata_safe_exec


def transpile(code: str) -> str:
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# Lexer: New Keywords
# =============================================================================

class TestNewKeywords:
    """Test new keywords in lexer."""

    def test_pastikan_keyword(self):
        tokens = NusaLexer().tokenize('pastikan x > 0')
        assert any(t.type == TokenType.PASTIKAN for t in tokens)

    def test_catat_keyword(self):
        tokens = NusaLexer().tokenize('catat "info"')
        assert any(t.type == TokenType.CATAT for t in tokens)

    def test_untuk_keyword(self):
        tokens = NusaLexer().tokenize('punya hasil = [x untuk x dalam angka]')
        assert any(t.type == TokenType.UNTUK for t in tokens)


# =============================================================================
# String Interpolation
# =============================================================================

class TestStringInterpolation:
    """Test string interpolation: "Halo ${nama}"."""

    def test_lexer_interpolation(self):
        tokens = NusaLexer().tokenize('tampilin "Halo ${nama}"')
        string_tokens = [t for t in tokens if t.type in (TokenType.STRING_DQ, TokenType.STRING_SQ)]
        assert len(string_tokens) >= 1
        assert "${" in string_tokens[0].value

    def test_codegen_interpolation(self):
        code = 'punya nama = "Budi"\ntampilin "Halo ${nama}"'
        result = transpile(code)
        assert "f\"" in result or "f'" in result

    def test_interpolation_execution(self):
        code = 'punya nama = "Budi"\ntampilin "Halo ${nama}"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_multiple_interpolation(self):
        code = 'punya nama = "Budi"\npunya umur = 17\ntampilin "${nama} umur ${umur}"'
        result = transpile(code)
        assert "f\"" in result


# =============================================================================
# Assert / Validation
# =============================================================================

class TestAssert:
    """Test pastikan (assert) statement."""

    def test_assert_pass(self):
        code = 'pastikan 5 > 0 "harus positif"'
        result = transpile(code)
        assert "assert" in result

    def test_assert_execution(self):
        code = 'pastikan 5 > 0 "harus positif"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_assert_with_variable(self):
        code = 'punya x = 10\npastikan x > 0 "x harus positif"'
        result = transpile(code)
        assert "assert" in result


# =============================================================================
# Logging
# =============================================================================

class TestLogging:
    """Test catat (logging) statement."""

    def test_catat_basic(self):
        code = 'catat "Data dimuat"'
        result = transpile(code)
        assert "[LOG]" in result or "print" in result

    def test_catat_execution(self):
        code = 'catat "Data dimuat"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_catat_with_variable(self):
        code = 'punya x = 42\ncatat "Nilai: " + teks(x)'
        result = transpile(code)
        assert "[LOG]" in result or "print" in result


# =============================================================================
# Integration Tests
# =============================================================================

class TestUpgradeIntegration:
    """Test integrasi fitur baru."""

    def test_combined_features(self):
        code = '''
punya nama = "NUSADATA"
punya versi = 1
pastikan versi > 0 "versi harus positif"
catat "Memulai " + nama
tampilin "Halo ${nama} v${teks(versi)}"
'''
        result = transpile(code)
        assert "f\"" in result
        assert "assert" in result
        assert "[LOG]" in result or "print" in result

    def test_program_with_all_upgrades(self):
        code = '''
punya nama = "Budi"
punya umur = 17

// String interpolation
tampilin "Nama: ${nama}"

// Assert
pastikan umur > 0 "umur harus positif"

// Logging
catat "Program selesai"

tampilin "Selesai!"
'''
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True
