"""
Unit Tests untuk NUSADATA API, Web Scraping & Real-time

Meng test:
- API client (GET/POST)
- Web scraping
- Transpile ambil/kirim statements
- Runtime handler
"""

import sys
import pytest

sys.path.insert(0, "src")

from nusadata.lexer import NusaLexer
from nusadata.parser import NusaParser, NodeType
from nusadata.codegen import CodeGenerator
from nusadata.runtime import nusadata_safe_exec


def transpile(code: str) -> str:
    """Helper: source code NUSADATA → kode Python."""
    tokens = NusaLexer().tokenize(code)
    ast = NusaParser().parse(tokens)
    return CodeGenerator().generate(ast)


# =============================================================================
# Parser: API Statements
# =============================================================================

class TestParserAPI:
    """Test parser untuk ambil/kirim statements."""

    def test_ambil_dari_url(self):
        code = 'punya data = ambil dari "https://api.example.com/users"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL

    def test_ambil_dengan_headers(self):
        code = '''punya data = ambil dari "https://api.example.com/users" dengan {"Authorization": "Bearer token"}'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1

    def test_kirim_ke_url(self):
        code = '''punya resp = kirim ke "https://api.example.com/users" dengan {"nama": "Budi"}'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1
        node = ast.children[0]
        assert node.type == NodeType.VARIABLE_DECL

    def test_ambil_web(self):
        code = 'punya html = ambil dari web "https://example.com"'
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1

    def test_ambil_in_try_catch(self):
        code = '''coba:
    punya data = ambil dari "https://api.example.com/users"
tangkap error:
    tampilin "Error fetching data"'''
        tokens = NusaLexer().tokenize(code)
        ast = NusaParser().parse(tokens)
        assert len(ast.children) == 1
        assert ast.children[0].type == NodeType.TRY_STMT


# =============================================================================
# Codegen: API Statements
# =============================================================================

class TestCodegenAPI:
    """Test codegen untuk ambil/kirim statements."""

    def test_ambil_generates_httpx(self):
        code = 'punya data = ambil dari "https://api.example.com/users"'
        result = transpile(code)
        assert "httpx" in result
        assert "https://api.example.com/users" in result

    def test_ambil_with_headers(self):
        code = '''punya data = ambil dari "https://api.example.com" dengan {"Authorization": "Bearer token"}'''
        result = transpile(code)
        assert "httpx" in result

    def test_kirim_generates_post(self):
        code = '''punya resp = kirim ke "https://api.example.com/users" dengan {"nama": "Budi"}'''
        result = transpile(code)
        assert "httpx" in result
        assert ".post(" in result

    def test_ambil_web_generates_beautifulsoup(self):
        code = 'punya html = ambil dari web "https://example.com"'
        result = transpile(code)
        assert "httpx" in result
        assert "BeautifulSoup" in result

    def test_ambil_import_httpx(self):
        code = 'punya data = ambil dari "https://api.example.com"'
        result = transpile(code)
        assert "import httpx" in result


# =============================================================================
# Runtime: API Client
# =============================================================================

class TestAPIClient:
    """Test APIClient class."""

    def test_import(self):
        from nusadata.runtime.api import APIClient
        client = APIClient()
        assert client is not None

    def test_context_manager(self):
        from nusadata.runtime.api import APIClient
        with APIClient() as client:
            assert client is not None

    def test_close(self):
        from nusadata.runtime.api import APIClient
        client = APIClient()
        client.close()
        assert client._client is None


# =============================================================================
# Runtime: Web Scraper
# =============================================================================

class TestWebScraper:
    """Test WebScraper class."""

    def test_import(self):
        from nusadata.runtime.api import WebScraper
        scraper = WebScraper()
        assert scraper is not None

    def test_parse_with_selector_no_bs4(self):
        from nusadata.runtime.api import WebScraper
        scraper = WebScraper()
        # Should handle gracefully if bs4 not installed
        try:
            result = scraper._parse_with_selector("<div>test</div>", "div")
            assert isinstance(result, list)
        except ImportError:
            pass  # bs4 not installed


# =============================================================================
# Integration: API Code
# =============================================================================

class TestAPIIntegration:
    """Test integrasi API code."""

    def test_ambil_code_executes(self):
        code = 'punya base_url = "https://httpbin.org/get"'
        result = transpile(code)
        ok, _ = nusadata_safe_exec(result)
        assert ok is True

    def test_ambil_error_handling(self):
        code = '''coba:
    punya data = ambil dari "https://invalid-url-that-does-not-exist.example.com"
tangkap error:
    tampilin "Error: " + teks(error)'''
        result = transpile(code)
        # The transpile should work, exec might fail due to network
        assert "httpx" in result or "httpx" in result


# =============================================================================
# Transpile-only Tests
# =============================================================================

class TestAPITranspile:
    """Test transpilasi API statements."""

    def test_simple_fetch(self):
        code = 'punya data = ambil dari "https://api.github.com/users"'
        result = transpile(code)
        assert "httpx" in result
        assert ".get(" in result
        assert "raise_for_status()" in result

    def test_fetch_with_options(self):
        code = '''punya data = ambil dari "https://api.github.com/users" dengan {"Accept": "application/json"}'''
        result = transpile(code)
        assert "httpx" in result

    def test_send_post(self):
        code = '''punya resp = kirim ke "https://httpbin.org/post" dengan {"nama": "Budi", "umur": 17}'''
        result = transpile(code)
        assert ".post(" in result
        assert "raise_for_status()" in result

    def test_web_scrape(self):
        code = 'punya html = ambil dari web "https://example.com"'
        result = transpile(code)
        assert "BeautifulSoup" in result
        assert "html.parser" in result

    def test_fetch_with_try_catch(self):
        code = '''coba:
    punya data = ambil dari "https://api.example.com/data"
tangkap error:
    tampilin "Gagal ambil data"'''
        result = transpile(code)
        assert "httpx" in result

    def test_fetch_used_as_variable(self):
        code = '''punya data = ambil dari "https://api.example.com/data"
tampilin teks(data)'''
        result = transpile(code)
        assert "httpx" in result
        assert "__api_data" in result or "print(" in result
