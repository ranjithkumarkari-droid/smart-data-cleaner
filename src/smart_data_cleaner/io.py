"""CSV and optional Excel I/O. All cell values are represented as text."""
import csv
from pathlib import Path
from .core import _table


def _excel():
    try:
        import openpyxl
        return openpyxl
    except ImportError as exc:
        raise ValueError("Excel support requires: pip install '.[excel]'") from exc


def _validate_delimiter(delimiter):
    if len(delimiter) != 1 or delimiter in {'\r', '\n', '"', '\x00'}:
        raise ValueError("Delimiter must be one character other than a quote or newline.")


def read_table(path, *, delimiter=",", encoding="utf-8-sig", sheet=None):
    """Read CSV or one XLSX worksheet. Reject malformed/ragged CSV."""
    path = Path(path)
    if path.suffix.lower() == ".csv":
        if sheet is not None:
            raise ValueError("Sheet selection is supported only for XLSX.")
        _validate_delimiter(delimiter)
        with path.open(encoding=encoding, newline="") as file:
            reader = csv.reader(file, delimiter=delimiter, strict=True)
            headers = next(reader, None)
            if not headers:
                raise ValueError("Input is empty or has no header.")
            rows = [[""] * len(headers) if not row else row for row in reader]
    elif path.suffix.lower() == ".xlsx":
        book = _excel().load_workbook(path, read_only=True, data_only=False)
        try:
            if sheet is not None and sheet not in book.sheetnames:
                raise ValueError(f"Worksheet not found: {sheet}")
            ws = book[sheet] if sheet is not None else book.active
            values = iter(ws.iter_rows(values_only=True))
            convert = lambda row: ["" if v is None else str(v) for v in row]
            headers = convert(next(values, ()))
            rows = [convert(row) for row in values]
        finally:
            book.close()
    else:
        raise ValueError("Input must be a .csv or .xlsx file.")
    return _table(headers, rows)


def write_table(path, headers, rows, *, delimiter=",", encoding="utf-8",
                force=False):
    """Write text cells. Avoid overwrites by default; XLSX cells are literal text."""
    path = Path(path)
    headers, rows = _table(headers, rows)
    suffix = path.suffix.lower()
    if suffix not in {".csv", ".xlsx"}:
        raise ValueError("Output must be a .csv or .xlsx file.")
    if suffix == ".csv":
        _validate_delimiter(delimiter)
        with path.open("w" if force else "x", encoding=encoding, newline="") as file:
            writer = csv.writer(file, delimiter=delimiter)
            writer.writerow(headers)
            writer.writerows(rows)
    else:
        excel = _excel()
        book = excel.Workbook()
        ws = book.active
        ws.title = "cleaned"
        try:
            for row_number, row in enumerate([headers, *rows], 1):
                for col_number, value in enumerate(row, 1):
                    if len(value) > 32767:
                        raise ValueError("Excel cells cannot exceed 32767 characters.")
                    cell = ws.cell(row_number, col_number, value)
                    cell.data_type = "s"
            with path.open("wb" if force else "xb") as file:
                book.save(file)
        finally:
            book.close()
