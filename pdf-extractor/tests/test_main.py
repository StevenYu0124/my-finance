import pytest
from pathlib import Path
from unittest.mock import patch
from main import main, process_file

TESTS_DIR = Path(__file__).parent


class TestMain:
    def test_directory_with_no_pdfs_exits_with_error(self, capsys):
        with patch("sys.argv", ["pdf-extractor", str(TESTS_DIR)]):
            with pytest.raises(SystemExit) as exc_info:
                main()

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert f"No PDF files found in {TESTS_DIR}" in captured.err

    def test_invalid_path(self, capsys):
        with patch("sys.argv", ["pdf-extractor", 'invalid path']):
            with pytest.raises(SystemExit) as exc_info:
                main()

        assert exc_info.value.code == 1
        captured = capsys.readouterr()
        assert "Error: invalid path is not a file or directory" in captured.err

    def test_single_file_processes_and_writes_json(self, tmp_path):
        pdf_path = tmp_path / "statement.pdf"
        pdf_path.touch()
        mock_data = {"period": {"start": "01-01-2024", "end": "31-01-2024"}}

        with patch("sys.argv", ["pdf-extractor", str(pdf_path)]), \
             patch("main.extract", return_value=mock_data):
            main()

        assert (tmp_path / "statement.json").exists()

    def test_directory_with_multiple_pdfs_writes_all_json(self, tmp_path):
        for name in ["a.pdf", "b.pdf", "c.pdf"]:
            (tmp_path / name).touch()
        mock_data = {"period": {"start": "01-01-2024", "end": "31-01-2024"}}

        with patch("sys.argv", ["pdf-extractor", str(tmp_path)]), \
             patch("main.extract", return_value=mock_data):
            main()

        assert (tmp_path / "a.json").exists()
        assert (tmp_path / "b.json").exists()
        assert (tmp_path / "c.json").exists()


class TestProcessFile:
    def test_calls_extract_and_writes_json(self, tmp_path):
        pdf_path = tmp_path / "statement.pdf"
        mock_data = {"period": {"start": "01-01-2024", "end": "31-01-2024"}}

        with patch("main.extract", return_value=mock_data) as mock_extract:
            process_file(pdf_path, tmp_path)

        mock_extract.assert_called_once_with(str(pdf_path))
        assert (tmp_path / "statement.json").exists()
