# Smart Data Cleaner

A small, local-first Python toolkit for cleaning tabular data and producing transparent data-quality reports. No AI API, web service, or account is required.

## Features

- Profile CSV and XLSX files: row counts, missing cells, distinct nonempty values, and exact duplicate rows.
- Normalize column names to lowercase underscore-separated names and resolve collisions.
- Trim surrounding whitespace and remove fully blank rows by default.
- Optionally remove duplicate rows, recognize custom missing-value markers, fill blanks, or drop incomplete rows.
- Save a JSON audit report showing before/after counts and each transformation.
- Keep identifiers such as CSV text `001` intact; never overwrite the source through the CLI.
- CSV support uses only the Python standard library. Excel support is optional.

## Quick start

Install Python 3.10 or newer. Open a terminal in the repository folder.

```sh
python -m pip install .
smart-clean --help
smart-clean profile examples/messy_customers.csv
smart-clean clean examples/messy_customers.csv cleaned.csv --deduplicate --missing-token NA --fill-missing Unknown --report report.json
```

The example converts six synthetic data rows into four cleaned rows. Expected outputs are included in the examples folder. You can also run `python -m smart_data_cleaner` instead of `smart-clean`.

Excel support:

```sh
python -m pip install ".[excel]"
smart-clean clean workbook.xlsx cleaned.xlsx --sheet Customers --report report.json
```

Use a different output name or `--force` for existing outputs. The source, output and report paths must remain distinct.

## Cleaning options

| Option | Behavior |
| --- | --- |
| `--no-trim` | Preserve surrounding whitespace. |
| `--keep-headers` | Preserve header text, including duplicates. |
| `--keep-empty` | Retain fully blank rows. |
| `--deduplicate` | Keep the first exact matching row after transformations. |
| `--missing-token TEXT` | Treat this text as empty, case-insensitively; repeat to add more. |
| `--fill-missing TEXT` | Replace blank cells in retained rows. |
| `--drop-missing` | Drop any row containing a blank; mutually exclusive with filling. |
| `--delimiter CHAR` | Choose a CSV separator for reading/writing. |
| `--encoding NAME` | Choose CSV input encoding (default UTF-8 with optional BOM). |
| `--sheet NAME` | Select an Excel input worksheet. |
| `--report PATH` | Save quality counts and header mappings as JSON. |

Order: trim, recognize missing markers, remove empty rows, drop or fill missing cells, then deduplicate. Header normalization is separate. Blank means an empty text value after the selected transformations. No automatic guessing of dates, numbers, or missing-value tokens.

## Python API

```python
from smart_data_cleaner import CleanOptions, clean_table, read_table, write_table

headers, rows = read_table("examples/messy_customers.csv")
result = clean_table(headers, rows, CleanOptions(
    deduplicate=True, missing_tokens=("NA",), fill_missing="Unknown"
))
write_table("cleaned.csv", result.headers, result.rows)
print(result.report["changes"])
```

The cleaning API does not mutate its inputs. The file API refuses to overwrite existing files unless `force=True` is explicitly supplied; unlike the CLI, API callers must themselves ensure the output is not their original source.

## Limitations and privacy

- Designed for small to medium files: data is held in memory. It is not a streaming ETL system.
- XLSX processing is tabular, one sheet per operation, not a lossless workbook editor. Cell types, styles, charts, merged-cell layout, and number formatting are not preserved. Formula expressions are read as text, not calculated; XLSX output stores literal text.
- CSV output preserves text and may be interpreted as formulas by spreadsheet applications; do not open untrusted CSV output in a spreadsheet without appropriate import safeguards. XLSX output explicitly stores text cells.
- CSV rows with inconsistent widths are rejected, except wholly blank record lines, which represent blank rows. Reports include header names but not raw cell values. Header names may still be sensitive; inspect before sharing.
- All processing is local. Never commit real customer datasets, credentials, or personally identifying data. Output and report writes are separate, not a transaction; an I/O failure may leave a partial output.
- No published PyPI package or hosted service is claimed. Installation is from the repository.

## Development

```sh
python -m pip install -e ".[excel]"
python -m unittest discover -s tests -v
```

The GitHub Actions workflow runs the test suite on Windows and Linux across Python 3.10–3.13 when pushed. See [CONTRIBUTING.md](CONTRIBUTING.md) and [publishing guide](docs/PUBLISHING.md).

## License

MIT — see [LICENSE](LICENSE).
