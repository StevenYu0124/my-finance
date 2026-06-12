# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

A Python CLI tool that extracts tables from Tiger Broker PDF account statements and outputs structured JSON. The single subproject lives in `pdf-extractor/`.

## Commands

All commands should be run from `pdf-extractor/`. The project uses `uv` for dependency management and Python 3.12.

```bash
# Install dependencies
uv sync

# Run the CLI
uv run pdf-extractor <input.pdf>            # single file → JSON next to PDF
uv run pdf-extractor <dir/> -o <out_dir/>   # batch process all PDFs in a directory

# Or invoke directly
uv run python main.py <input.pdf>
```

```bash
# Run all tests with per-file coverage (--cov=. covers all source files; term-missing shows uncovered line numbers)
uv run pytest tests/ -v --cov=. --cov-report=term-missing

# Generate HTML coverage report (open htmlcov/index.html in a browser to see line-by-line coverage)
uv run pytest tests/ -v --cov=. --cov-report=term-missing --cov-report=html
```

## Architecture

Two modules, one data flow:

**`main.py`** — CLI entrypoint. Parses arguments, resolves input (single file or directory glob), calls `extract()`, writes `<stem>.json` next to the source PDF.

**`tiger_extractor.py`** — All extraction logic:
- `extract(pdf_path)` — top-level: opens PDF via `pdfplumber`, iterates pages, merges continuation tables (detected by matching header rows), collects table names, converts to JSON dict, appends `period` key.
- `find_start_end_date(page)` — scans page-1 text for the line `"Activity Statement : <start> - <end>"`.
- `find_table_names(page, header_rows)` — maps each table back to its name by finding the header row in the raw page text and reading the line immediately above it. Handles the `"Currency: ..."` prefix pattern by also grabbing the line two rows up.
- `table_to_json(table_names, tables)` — zips names with `pdfplumber` list-of-lists tables into a dict of `{name: [{col: value, ...}]}`.
- `coerce(value)` — converts numeric strings to `float`; leaves others as strings.
- `parse_period(period_str)` — converts `"DD.MM.YYYY - DD.MM.YYYY"` to `{"start": "DD-MM-YYYY", "end": "DD-MM-YYYY"}`.

The output JSON shape is `{<table_name>: [{<col>: <value>}], ..., "period": {"start": ..., "end": ...}}`.
