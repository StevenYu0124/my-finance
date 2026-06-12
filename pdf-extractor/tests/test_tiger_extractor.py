from unittest.mock import MagicMock
from tiger_extractor import coerce, parse_period, table_to_json, find_start_end_date


class TestCoerce:
    def test_numeric_string_becomes_float(self):
        assert coerce("1.23") == 1.23

    def test_integer_string_becomes_float(self):
        assert coerce("100") == 100.0

    def test_non_numeric_string_unchanged(self):
        assert coerce("AAPL") == "AAPL"

    def test_empty_string_unchanged(self):
        assert coerce("") == ""

    def test_non_string_unchanged(self):
        assert coerce(None) is None


class TestParsePeriod:
    def test_parses_start_and_end(self):
        result = parse_period("01.01.2020 - 31.12.2020")
        assert result == {"start": "01-01-2020", "end": "31-12-2020"}

    def test_dots_replaced_with_dashes(self):
        result = parse_period("15.06.2023 - 30.06.2023")
        assert result["start"] == "15-06-2023"
        assert result["end"] == "30-06-2023"


class TestTableToJson:
    def test_basic_table(self):
        names = ["Trades"]
        tables = [
            [["Symbol", "Qty", "Price"], ["AAPL", "10", "150.0"]],
        ]
        result = table_to_json(names, tables)
        assert result == {
            "Trades": [{"Symbol": "AAPL", "Qty": 10.0, "Price": 150.0}]
        }

    def test_empty_table(self):
        result = table_to_json(["Empty"], [[]])
        assert result == {"Empty": []}

    def test_multiple_rows(self):
        names = ["Positions"]
        tables = [
            [["Symbol", "Value"], ["AAPL", "1000"], ["GOOG", "2000"]],
        ]
        result = table_to_json(names, tables)
        assert len(result["Positions"]) == 2
        assert result["Positions"][1]["Symbol"] == "GOOG"

class TestFindStartEndDate:
    def test_find_start_end_date_found(self):
        page = MagicMock()
        page.extract_text.return_value = (
            "Some header\n"
            "Activity Statement : 01.01.2024 - 31.01.2024\n"
            "More text"
        )
        result = find_start_end_date(page)
        assert result == "01.01.2024 - 31.01.2024"
    
    def test_find_start_end_date_not_found(self):
        page = MagicMock()
        page.extract_text.return_value = (
            "Some header\n"
            "More text"
        )
        result = find_start_end_date(page)
        assert result is None

    def test_find_start_end_date_none_page(self):
        page = MagicMock()
        page.extract_text.return_value = None
        result = find_start_end_date(page)
        assert result is None
