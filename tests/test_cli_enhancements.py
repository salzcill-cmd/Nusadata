"""
Unit Tests untuk NUSADATA CLI Enhancements (Bagian 5)

Meng test:
- install command
- packages command
- variabel command di REPL
- riwayat command di REPL
"""

import sys
import pytest
from click.testing import CliRunner

sys.path.insert(0, "src")

from nusadata.cli.main import cli
from nusadata.packages import PackageRegistry


@pytest.fixture
def runner():
    return CliRunner()


# =============================================================================
# Command: packages
# =============================================================================

class TestPackages:
    """Test packages command."""

    def test_packages_list(self, runner):
        result = runner.invoke(cli, ["packages"])
        assert result.exit_code == 0
        assert "nusadata.stats" in result.output
        assert "nusadata.viz" in result.output
        assert "nusadata.ml" in result.output

    def test_packages_shows_version(self, runner):
        result = runner.invoke(cli, ["packages"])
        assert "1.0.0" in result.output


# =============================================================================
# Command: install
# =============================================================================

class TestInstall:
    """Test install command."""

    def test_install_list_flag(self, runner):
        result = runner.invoke(cli, ["install", "--list"])
        assert result.exit_code == 0
        assert "nusadata.stats" in result.output

    def test_install_nonexistent_package(self, runner):
        result = runner.invoke(cli, ["install", "nonexistent.package"])
        assert result.exit_code != 0

    def test_install_valid_package(self, runner, monkeypatch):
        # Mock install_package to avoid actual pip install
        monkeypatch.setattr(PackageRegistry, "install_package", lambda name: True)
        monkeypatch.setattr(PackageRegistry, "get_installed_packages", lambda: [])
        result = runner.invoke(cli, ["install", "nusadata.stats"])
        assert result.exit_code == 0
        assert "berhasil diinstall" in result.output

    def test_install_already_installed(self, runner, monkeypatch):
        monkeypatch.setattr(PackageRegistry, "get_installed_packages", lambda: ["nusadata.stats"])
        result = runner.invoke(cli, ["install", "nusadata.stats"])
        assert result.exit_code == 0
        assert "sudah terinstall" in result.output

    def test_install_with_no_deps(self, runner, monkeypatch):
        monkeypatch.setattr(PackageRegistry, "install_package", lambda name: True)
        monkeypatch.setattr(PackageRegistry, "get_installed_packages", lambda: [])
        result = runner.invoke(cli, ["install", "nusadata.stats", "--no-deps"])
        assert result.exit_code == 0


# =============================================================================
# PackageRegistry
# =============================================================================

class TestPackageRegistry:
    """Test PackageRegistry class."""

    def test_get_available_packages(self):
        packages = PackageRegistry.get_available_packages()
        assert len(packages) >= 5
        assert "nusadata.stats" in packages
        assert "nusadata.viz" in packages
        assert "nusadata.ml" in packages

    def test_get_package_info(self):
        info = PackageRegistry.get_package_info("nusadata.stats")
        assert info is not None
        assert info["version"] == "1.0.0"
        assert "dependencies" in info

    def test_get_package_info_not_found(self):
        info = PackageRegistry.get_package_info("nonexistent")
        assert info is None

    def test_all_packages_have_required_fields(self):
        packages = PackageRegistry.get_available_packages()
        for name, info in packages.items():
            assert "version" in info, f"{name} missing version"
            assert "description" in info, f"{name} missing description"
            assert "dependencies" in info, f"{name} missing dependencies"
            assert "author" in info, f"{name} missing author"

    def test_all_packages_have_valid_dependencies(self):
        packages = PackageRegistry.get_available_packages()
        for name, info in packages.items():
            deps = info["dependencies"]
            assert isinstance(deps, list), f"{name} dependencies should be a list"


# =============================================================================
# REPL commands
# =============================================================================

class TestReplCommands:
    """Test REPL-specific commands."""

    def test_variabel_empty(self, runner):
        result = runner.invoke(cli, ["mulai"], input="variabel\nkeluar\n")
        assert result.exit_code == 0

    def test_variabel_with_data(self, runner):
        result = runner.invoke(cli, ["mulai"], input='punya x = 42\nvariabel\nkeluar\n')
        assert result.exit_code == 0

    def test_riwayat_empty(self, runner):
        result = runner.invoke(cli, ["mulai"], input="riwayat\nkeluar\n")
        assert result.exit_code == 0

    def test_riwayat_with_commands(self, runner):
        result = runner.invoke(cli, ["mulai"], input='punya x = 1\npunya y = 2\nriwayat\nkeluar\n')
        assert result.exit_code == 0

    def test_bantuan_in_repl(self, runner):
        result = runner.invoke(cli, ["mulai"], input="bantuan\nkeluar\n")
        assert result.exit_code == 0
        assert "Bantuan" in result.output or "bantuan" in result.output

    def test_bersihkan_in_repl(self, runner):
        result = runner.invoke(cli, ["mulai"], input="bersihkan\nkeluar\n")
        assert result.exit_code == 0

    def test_multi_line_function(self, runner):
        result = runner.invoke(cli, ["mulai"], input='aksi tambah(a, b):\n    balikin a + b\npunya h = tambah(3, 4)\ntampilin teks(h)\nkeluar\n')
        assert result.exit_code == 0
        assert "7" in result.output

    def test_multi_line_if_else(self, runner):
        code = 'punya x = 10\nkalo x > 5:\n    tampilin "Besar"\nkalo_gak:\n    tampilin "Kecil"\nkeluar\n'
        result = runner.invoke(cli, ["mulai"], input=code)
        assert result.exit_code == 0
        assert "Besar" in result.output

    def test_persistent_variables(self, runner):
        result = runner.invoke(cli, ["mulai"], input='punya x = 10\npunya y = x + 5\ntampilin teks(y)\nkeluar\n')
        assert result.exit_code == 0
        assert "15" in result.output

    def test_error_handling_in_repl(self, runner):
        result = runner.invoke(cli, ["mulai"], input='punya x = int("abc")\nkeluar\n')
        assert result.exit_code == 0
        # Should show error but not crash
        assert "Error" in result.output or "error" in result.output.lower()

    def test_exit_commands(self, runner):
        for cmd in ("keluar", "exit", "quit"):
            result = runner.invoke(cli, ["mulai"], input=f"{cmd}\n")
            assert result.exit_code == 0
            assert "Sampai jumpa" in result.output or "sampai jumpa" in result.output.lower()
