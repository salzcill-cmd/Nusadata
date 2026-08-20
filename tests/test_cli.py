"""
Unit Tests untuk NUSADATA CLI

Menggunakan click.testing.CliRunner untuk meng-test
semua CLI commands tanpa menjalankan subprocess.
"""

import sys
import tempfile
from pathlib import Path

import pytest
from click.testing import CliRunner

sys.path.insert(0, "src")

from nusadata.cli.main import cli


@pytest.fixture
def runner():
    return CliRunner()


@pytest.fixture
def sample_nds(tmp_path):
    """Buat file .nds sementara untuk testing."""
    f = tmp_path / "test.nds"
    f.write_text('tampilin "Halo, Dunia!"\n', encoding="utf-8")
    return f


@pytest.fixture
def sample_var_nds(tmp_path):
    """Buat file .nds dengan variabel."""
    f = tmp_path / "test_var.nds"
    f.write_text(
        'punya nama = "Budi"\n'
        'punya umur = 17\n'
        'tampilin "Nama: " + nama\n',
        encoding="utf-8",
    )
    return f


@pytest.fixture
def sample_func_nds(tmp_path):
    """Buat file .nds dengan fungsi."""
    f = tmp_path / "test_func.nds"
    f.write_text(
        'aksi tambah(a, b):\n'
        '    balikin a + b\n\n'
        'punya hasil = tambah(3, 4)\n'
        'tampilin teks(hasil)\n',
        encoding="utf-8",
    )
    return f


@pytest.fixture
def sample_if_nds(tmp_path):
    """Buat file .nds dengan if-else."""
    f = tmp_path / "test_if.nds"
    f.write_text(
        'punya umur = 17\n'
        'kalo umur >= 17:\n'
        '    tampilin "Dewasa"\n'
        'kalo_gak:\n'
        '    tampilin "Anak-anak"\n',
        encoding="utf-8",
    )
    return f


@pytest.fixture
def sample_loop_nds(tmp_path):
    """Buat file .nds dengan loop."""
    f = tmp_path / "test_loop.nds"
    f.write_text(
        'ulang i dari 1 sampai 3:\n'
        '    tampilin teks(i)\n',
        encoding="utf-8",
    )
    return f


# =============================================================================
# Command: versi
# =============================================================================

class TestVersi:
    """Test command versi."""

    def test_versi(self, runner):
        result = runner.invoke(cli, ["versi"])
        assert result.exit_code == 0
        assert "3.0.0" in result.output


# =============================================================================
# Command: jalankan
# =============================================================================

class TestJalankan:
    """Test command jalankan."""

    def test_jalankan_hello_world(self, runner, sample_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_nds)])
        assert result.exit_code == 0
        assert "Halo, Dunia!" in result.output

    def test_jalankan_with_variables(self, runner, sample_var_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_var_nds)])
        assert result.exit_code == 0
        assert "Budi" in result.output

    def test_jalankan_with_function(self, runner, sample_func_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_func_nds)])
        assert result.exit_code == 0
        assert "7" in result.output

    def test_jalankan_with_if_else(self, runner, sample_if_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_if_nds)])
        assert result.exit_code == 0
        assert "Dewasa" in result.output

    def test_jalankan_with_loop(self, runner, sample_loop_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_loop_nds)])
        assert result.exit_code == 0
        assert "1" in result.output
        assert "2" in result.output
        assert "3" in result.output

    def test_jalankan_file_not_found(self, runner):
        result = runner.invoke(cli, ["jalankan", "nonexistent.nds"])
        assert result.exit_code != 0

    def test_jalankan_wrong_extension(self, runner, tmp_path):
        f = tmp_path / "test.py"
        f.write_text('print("hello")\n')
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code != 0
        assert ".nds" in result.output

    def test_jalankan_debug_flag(self, runner, sample_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_nds), "--debug"])
        assert result.exit_code == 0
        assert 'print("Halo, Dunia!")' in result.output

    def test_jalankan_no_exec_flag(self, runner, sample_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_nds), "--no-exec"])
        assert result.exit_code == 0
        # Should output Python code, not execute it
        assert 'print("Halo, Dunia!")' in result.output

    def test_jalankan_output_file(self, runner, sample_nds, tmp_path):
        output_file = tmp_path / "output.py"
        result = runner.invoke(cli, ["jalankan", str(sample_nds), "-o", str(output_file)])
        assert result.exit_code == 0
        assert output_file.exists()
        content = output_file.read_text()
        assert 'print("Halo, Dunia!")' in content

    def test_jalankan_show_ast(self, runner, sample_nds):
        result = runner.invoke(cli, ["jalankan", str(sample_nds), "--show-ast"])
        assert result.exit_code == 0
        assert "Halo, Dunia!" in result.output

    def test_jalankan_syntax_error(self, runner, tmp_path):
        f = tmp_path / "error.nds"
        f.write_text('punya = 5\n', encoding="utf-8")  # Missing identifier
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code != 0

    def test_jalankan_for_loop(self, runner, tmp_path):
        f = tmp_path / "loop.nds"
        f.write_text(
            'ulang i dari 1 sampai 5:\n'
            '    tampilin teks(i)\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "1" in result.output
        assert "5" in result.output

    def test_jalankan_while_loop(self, runner, tmp_path):
        f = tmp_path / "while.nds"
        f.write_text(
            'punya x = 1\n'
            'ulang x <= 3:\n'
            '    tampilin teks(x)\n'
            '    x += 1\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "1" in result.output

    def test_jalankan_foreach(self, runner, tmp_path):
        f = tmp_path / "foreach.nds"
        f.write_text(
            'punya buah = ["apel", "mangga"]\n'
            'setiap b dalam buah:\n'
            '    tampilin b\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "apel" in result.output
        assert "mangga" in result.output

    def test_jalankan_try_catch(self, runner, tmp_path):
        f = tmp_path / "try.nds"
        f.write_text(
            'coba:\n'
            '    tampilin "OK"\n'
            'tangkap error:\n'
            '    tampilin "Error"\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "OK" in result.output

    def test_jalankan_class_definition(self, runner, tmp_path):
        f = tmp_path / "class.nds"
        f.write_text(
            'bentuk Produk:\n'
            '    nama: teks\n'
            '    harga: angka\n\n'
            'tampilin "Kelas Produk dibuat"\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "Kelas Produk dibuat" in result.output

    def test_jalankan_function_with_return(self, runner, tmp_path):
        f = tmp_path / "func_return.nds"
        f.write_text(
            'aksi kali_dua(x):\n'
            '    balikin x * 2\n\n'
            'punya hasil = kali_dua(5)\n'
            'tampilin teks(hasil)\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "10" in result.output

    def test_jalankan_compound_assignment(self, runner, tmp_path):
        f = tmp_path / "compound.nds"
        f.write_text(
            'punya x = 10\n'
            'x += 5\n'
            'x -= 2\n'
            'tampilin teks(x)\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "13" in result.output

    def test_jalankan_boolean_operators(self, runner, tmp_path):
        f = tmp_path / "bool.nds"
        f.write_text(
            'punya a = bener\n'
            'punya b = salah\n'
            'kalo a dan b == salah:\n'
            '    tampilin "OK"\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "OK" in result.output

    def test_jalankan_string_operations(self, runner, tmp_path):
        f = tmp_path / "str.nds"
        f.write_text(
            'punya depan = "Halo"\n'
            'punya belakang = "Dunia"\n'
            'tampilin depan + " " + belakang\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "Halo Dunia" in result.output

    def test_jalankan_list_literal(self, runner, tmp_path):
        f = tmp_path / "list.nds"
        f.write_text(
            'punya angka = [1, 2, 3, 4, 5]\n'
            'tampilin teks(panjang(angka))\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "5" in result.output

    def test_jalankan_dict_operations(self, runner, tmp_path):
        f = tmp_path / "dict.nds"
        f.write_text(
            'punya data = {"nama": "Budi", "umur": 17}\n'
            'tampilin data["nama"]\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "Budi" in result.output


# =============================================================================
# Command: kompile
# =============================================================================

class TestKompile:
    """Test command kompile."""

    def test_kompile(self, runner, sample_nds, tmp_path):
        output = tmp_path / "output.py"
        result = runner.invoke(cli, ["kompile", str(sample_nds), "-o", str(output)])
        assert result.exit_code == 0
        assert output.exists()
        content = output.read_text()
        assert 'print("Halo, Dunia!")' in content

    def test_kompile_default_output(self, runner, sample_nds):
        result = runner.invoke(cli, ["kompile", str(sample_nds)])
        assert result.exit_code == 0
        # Should create .py file next to .nds file
        expected_output = sample_nds.with_suffix(".py")
        assert expected_output.exists()
        # Cleanup
        expected_output.unlink()

    def test_kompile_file_not_found(self, runner):
        result = runner.invoke(cli, ["kompile", "nonexistent.nds"])
        assert result.exit_code != 0

    def test_kompile_wrong_extension(self, runner, tmp_path):
        f = tmp_path / "test.py"
        f.write_text('print("hello")\n')
        result = runner.invoke(cli, ["kompile", str(f)])
        assert result.exit_code != 0

    def test_kompile_with_function(self, runner, sample_func_nds, tmp_path):
        output = tmp_path / "func.py"
        result = runner.invoke(cli, ["kompile", str(sample_func_nds), "-o", str(output)])
        assert result.exit_code == 0
        content = output.read_text()
        assert "def tambah" in content
        assert "return" in content

    def test_kompile_with_if_else(self, runner, sample_if_nds, tmp_path):
        output = tmp_path / "ifelse.py"
        result = runner.invoke(cli, ["kompile", str(sample_if_nds), "-o", str(output)])
        assert result.exit_code == 0
        content = output.read_text()
        assert "if" in content
        assert "else:" in content


# =============================================================================
# Command: buat
# =============================================================================

class TestBuat:
    """Test command buat."""

    def test_buat_project(self, runner, tmp_path):
        project_dir = tmp_path / "my_project"
        result = runner.invoke(cli, ["buat", str(project_dir)])
        assert result.exit_code == 0
        assert project_dir.exists()
        assert (project_dir / "main.nds").exists()
        assert (project_dir / "example.nds").exists()
        assert (project_dir / "README.md").exists()
        assert (project_dir / ".gitignore").exists()
        assert (project_dir / "src").is_dir()
        assert (project_dir / "tests").is_dir()
        assert (project_dir / "data").is_dir()
        assert (project_dir / "output").is_dir()

    def test_buat_main_nds_content(self, runner, tmp_path):
        project_dir = tmp_path / "test_proj"
        runner.invoke(cli, ["buat", str(project_dir)])
        content = (project_dir / "main.nds").read_text()
        assert "tampilin" in content
        assert "Halo" in content

    def test_buat_example_nds_content(self, runner, tmp_path):
        project_dir = tmp_path / "test_proj"
        runner.invoke(cli, ["buat", str(project_dir)])
        content = (project_dir / "example.nds").read_text()
        assert "punya" in content
        assert "tampilin" in content
        assert "kalo" in content
        assert "aksi" in content

    def test_buat_already_exists(self, runner, tmp_path):
        project_dir = tmp_path / "existing"
        project_dir.mkdir()
        result = runner.invoke(cli, ["buat", str(project_dir)])
        assert result.exit_code != 0


# =============================================================================
# Command: dokumentasi
# =============================================================================

class TestDokumentasi:
    """Test command dokumentasi."""

    def test_dokumentasi(self, runner):
        result = runner.invoke(cli, ["dokumentasi"])
        assert result.exit_code == 0
        assert "nusadata.dev" in result.output


# =============================================================================
# Command: test
# =============================================================================

class TestTestCommand:
    """Test command test."""

    def test_test_runs(self, runner):
        result = runner.invoke(cli, ["test"])
        # Should not crash (exit code depends on test results)
        assert result.exit_code in (0, 1, 2)


# =============================================================================
# Edge Cases
# =============================================================================

class TestEdgeCases:
    """Test edge cases."""

    def test_empty_file(self, runner, tmp_path):
        f = tmp_path / "empty.nds"
        f.write_text("", encoding="utf-8")
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0

    def test_comments_only(self, runner, tmp_path):
        f = tmp_path / "comments.nds"
        f.write_text("// Ini komentar\n/* Multi baris */\n", encoding="utf-8")
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0

    def test_multiple_statements(self, runner, tmp_path):
        f = tmp_path / "multi.nds"
        f.write_text(
            'punya x = 1\n'
            'punya y = 2\n'
            'punya z = x + y\n'
            'tampilin teks(z)\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "3" in result.output

    def test_nested_structure(self, runner, tmp_path):
        f = tmp_path / "nested.nds"
        f.write_text(
            'kalo bener:\n'
            '    ulang i dari 1 sampai 3:\n'
            '        tampilin teks(i)\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "1" in result.output
        assert "3" in result.output

    def test_jalankan_with_comments(self, runner, tmp_path):
        f = tmp_path / "comments2.nds"
        f.write_text(
            '// Program analisis\n'
            'punya data = "penjualan"\n'
            '/* Ini komentar\n'
            '   multi baris */\n'
            'tampilin data\n',
            encoding="utf-8",
        )
        result = runner.invoke(cli, ["jalankan", str(f)])
        assert result.exit_code == 0
        assert "penjualan" in result.output
