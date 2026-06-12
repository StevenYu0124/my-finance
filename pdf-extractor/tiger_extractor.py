import pdfplumber

def extract(pdf_path):
    tables = []
    table_names = []
    start_end_date = None
    with pdfplumber.open(pdf_path) as pdf:
        for i, page in enumerate(pdf.pages):
            if i == 0:
                start_end_date = find_start_end_date(page)
            header_rows = []
            for table in page.extract_tables():
                if tables and table and tables[-1][0] == table[0]:
                    tables[-1].extend(table[1:])
                else:
                    tables.append(table)
                    header_rows.append(table[0])
            if header_rows:
                table_names.extend(find_table_names(page, header_rows))
    data = table_to_json(table_names, tables)
    data["period"] = parse_period(start_end_date)
    return data

def find_start_end_date(page):
    text = page.extract_text()
    if not text:
        return None
    lines = [line.strip() for line in text.split("\n")]
    for line in lines:
        if line.startswith("Activity Statement :"):
            return line.split(":", 1)[1].strip()
    return None

def find_table_names(page, header_rows):
    headers = iter(header_rows)
    table_names = []
    text = page.extract_text() or ""
    if not text:
        return table_names
    header_line = " ".join(cell for cell in next(headers) if cell).strip()
    lines = [line.strip() for line in text.split("\n")]
    for i, line in enumerate(lines):
        if i > 0 and line == header_line:
            table_name = lines[i - 1]
            if table_name.startswith("Currency:") and i > 1:
                table_name = lines[i - 2] + " " + table_name
            table_names.append(table_name)
            header_row = next(headers, None)
            if header_row is None:
                return table_names
            header_line = " ".join(cell for cell in header_row if cell).strip()
    return table_names

def table_to_json(table_names, tables):
    result = {}
    for name, table in zip(table_names, tables):
        if not table:
            result[name] = []
            continue
        headers = table[0]
        result[name] = [
            {headers[i]: coerce(cell) for i, cell in enumerate(row)}
            for row in table[1:]
        ]
    return result

def coerce(value):
    if not isinstance(value, str) or value == "":
        return value
    try:
        return float(value)
    except ValueError:
        return value

def parse_period(period_str):
    start, end = period_str.split(" - ")
    return {
        "start": start.replace(".", "-"),
        "end": end.replace(".", "-")
    } 
