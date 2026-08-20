"""
NUSADATA API Client

Modul ini menyediakan fitur HTTP request dan web scraping
untuk NUSADATA.

Support:
    - GET/POST/PUT/DELETE requests
    - JSON response parsing
    - Web scraping dengan CSS selector
    - Error handling ramah pengguna
"""

from __future__ import annotations

from typing import Any

try:
    import httpx
except ImportError:
    httpx = None  # type: ignore

try:
    from bs4 import BeautifulSoup
except ImportError:
    BeautifulSoup = None  # type: ignore


class APIClient:
    """
    Client untuk HTTP requests.

    Contoh:
        client = APIClient()
        data = client.get("https://api.example.com/users")
        data = client.post("https://api.example.com/users", json={"nama": "Budi"})
    """

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout
        self._client = None

    def _get_client(self) -> Any:
        if httpx is None:
            raise ImportError(
                "httpx tidak terinstal. Jalankan: pip install httpx"
            )
        if self._client is None:
            self._client = httpx.Client(timeout=self.timeout)
        return self._client

    def get(
        self,
        url: str,
        headers: dict[str, str] | None = None,
        params: dict[str, Any] | None = None,
    ) -> Any:
        """
        GET request.

        Args:
            url: URL endpoint
            headers: HTTP headers (optional)
            params: Query parameters (optional)

        Returns:
            Response data (auto-parse JSON jika applicable)
        """
        client = self._get_client()
        response = client.get(url, headers=headers, params=params)
        response.raise_for_status()
        return self._parse_response(response)

    def post(
        self,
        url: str,
        json: dict[str, Any] | None = None,
        data: Any = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """
        POST request.

        Args:
            url: URL endpoint
            json: JSON body (optional)
            data: Form data (optional)
            headers: HTTP headers (optional)

        Returns:
            Response data
        """
        client = self._get_client()
        response = client.post(url, json=json, data=data, headers=headers)
        response.raise_for_status()
        return self._parse_response(response)

    def put(
        self,
        url: str,
        json: dict[str, Any] | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """PUT request."""
        client = self._get_client()
        response = client.put(url, json=json, headers=headers)
        response.raise_for_status()
        return self._parse_response(response)

    def delete(
        self,
        url: str,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """DELETE request."""
        client = self._get_client()
        response = client.delete(url, headers=headers)
        response.raise_for_status()
        return self._parse_response(response)

    def _parse_response(self, response: Any) -> Any:
        """Parse response (JSON jika applicable, else text)."""
        content_type = response.headers.get("content-type", "")
        if "json" in content_type:
            return response.json()
        return response.text

    def close(self) -> None:
        """Tutup client."""
        if self._client:
            self._client.close()
            self._client = None

    def __enter__(self) -> APIClient:
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()


class WebScraper:
    """
    Scraper untuk web scraping.

    Contoh:
        scraper = WebScraper()
        data = scraper.scrape("https://example.com", selector="table.data")
    """

    def __init__(self, timeout: float = 30.0) -> None:
        self.timeout = timeout

    def scrape(
        self,
        url: str,
        selector: str | None = None,
        headers: dict[str, str] | None = None,
    ) -> Any:
        """
        Scrape halaman web.

        Args:
            url: URL halaman
            selector: CSS selector (optional)
            headers: HTTP headers (optional)

        Returns:
            Parsed data (list of dicts jika pakai selector, else HTML string)
        """
        if httpx is None:
            raise ImportError(
                "httpx tidak terinstal. Jalankan: pip install httpx"
            )

        client = httpx.Client(timeout=self.timeout)
        try:
            response = client.get(url, headers=headers)
            response.raise_for_status()
        finally:
            client.close()

        if selector:
            return self._parse_with_selector(response.text, selector)
        return response.text

    def _parse_with_selector(self, html: str, selector: str) -> list[dict[str, str]]:
        """Parse HTML dengan CSS selector."""
        if BeautifulSoup is None:
            raise ImportError(
                "beautifulsoup4 tidak terinstal. Jalankan: pip install beautifulsoup4"
            )

        soup = BeautifulSoup(html, "html.parser")
        elements = soup.select(selector)

        results = []
        for elem in elements:
            row = {}
            # Get all text content
            row["text"] = elem.get_text(strip=True)
            # Get attributes
            for attr_name, attr_val in elem.attrs.items():
                if isinstance(attr_val, list):
                    row[attr_name] = " ".join(attr_val)
                else:
                    row[attr_name] = attr_val
            # Get links
            links = elem.select("a[href]")
            if links:
                row["links"] = [a["href"] for a in links]
            results.append(row)

        return results

    def scrape_table(self, url: str, selector: str = "table") -> list[dict[str, str]]:
        """
        Scrape tabel HTML menjadi list of dicts.

        Args:
            url: URL halaman
            selector: CSS selector untuk tabel

        Returns:
            List of dicts (header sebagai keys)
        """
        if BeautifulSoup is None:
            raise ImportError(
                "beautifulsoup4 tidak terinstal. Jalankan: pip install beautifulsoup4"
            )

        if httpx is None:
            raise ImportError(
                "httpx tidak terinstal. Jalankan: pip install httpx"
            )

        client = httpx.Client(timeout=self.timeout)
        try:
            response = client.get(url)
            response.raise_for_status()
        finally:
            client.close()

        soup = BeautifulSoup(response.text, "html.parser")
        tables = soup.select(selector)

        if not tables:
            return []

        table = tables[0]
        rows = table.select("tr")

        if len(rows) < 2:
            return []

        # Header row
        headers = [th.get_text(strip=True) for th in rows[0].select("th, td")]

        # Data rows
        results = []
        for row in rows[1:]:
            cells = [td.get_text(strip=True) for td in row.select("td")]
            if len(cells) == len(headers):
                results.append(dict(zip(headers, cells)))

        return results
