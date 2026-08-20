"""
NUSADATA Packages — Package Manager

Modul ini menyediakan fitur install/manage packages untuk NUSADATA.
"""

from pathlib import Path

__all__ = ["PackageRegistry"]


class PackageRegistry:
    """
    Registry packages NUSADATA.

    Mengelola daftar packages yang tersedia dan status install.
    """

    REGISTRY_URL = "https://registry.nusadata.dev"
    LOCAL_REGISTRY = Path(__file__).parent / "registry.json"

    @classmethod
    def get_available_packages(cls) -> dict:
        """Dapatkan daftar semua packages yang tersedia."""
        import json

        if cls.LOCAL_REGISTRY.exists():
            with open(cls.LOCAL_REGISTRY, encoding="utf-8") as f:
                data = json.load(f)
            return data.get("packages", {})
        return {}

    @classmethod
    def get_package_info(cls, name: str) -> dict | None:
        """Dapatkan info package berdasarkan nama."""
        packages = cls.get_available_packages()
        return packages.get(name)

    @classmethod
    def get_installed_packages(cls) -> list[str]:
        """Dapatkan daftar packages yang sudah terinstall."""
        installed_file = Path.home() / ".nusadata" / "installed.json"
        if installed_file.exists():
            import json
            with open(installed_file, encoding="utf-8") as f:
                data = json.load(f)
            return list(data.get("packages", {}).keys())
        return []

    @classmethod
    def install_package(cls, name: str) -> bool:
        """Install package beserta dependencies."""
        import json

        info = cls.get_package_info(name)
        if not info:
            return False

        # Create .nusadata directory
        nusadata_dir = Path.home() / ".nusadata"
        nusadata_dir.mkdir(exist_ok=True)

        # Load installed packages
        installed_file = nusadata_dir / "installed.json"
        if installed_file.exists():
            with open(installed_file, encoding="utf-8") as f:
                installed = json.load(f)
        else:
            installed = {"packages": {}}

        # Install dependencies
        for dep in info.get("dependencies", []):
            cls._install_pip_package(dep)

        # Record installation
        installed["packages"][name] = {
            "version": info["version"],
            "dependencies": info.get("dependencies", []),
        }

        # Save
        with open(installed_file, "w", encoding="utf-8") as f:
            json.dump(installed, f, indent=2)

        return True

    @classmethod
    def uninstall_package(cls, name: str) -> bool:
        """Uninstall package."""
        import json

        installed_file = Path.home() / ".nusadata" / "installed.json"
        if not installed_file.exists():
            return False

        with open(installed_file, encoding="utf-8") as f:
            installed = json.load(f)

        if name not in installed.get("packages", {}):
            return False

        del installed["packages"][name]

        with open(installed_file, "w", encoding="utf-8") as f:
            json.dump(installed, f, indent=2)

        return True

    @classmethod
    def _install_pip_package(cls, package_name: str) -> bool:
        """Install pip package silently."""
        import subprocess
        import sys

        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", package_name, "-q"],
                capture_output=True,
                text=True,
            )
            return result.returncode == 0
        except Exception:
            return False
