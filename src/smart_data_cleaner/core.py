"""Pure cleaning operations on rectangular tables of text."""
from dataclasses import dataclass
import re
from typing import Iterable, Sequence


@dataclass(frozen=True)
class CleanOptions:
    trim: bool = True
    normalize_headers: bool = True
    drop_empty: bool = True
    deduplicate: bool = False
    missing_tokens: tuple[str, ...] = ()
    fill_missing: str | None = None
    drop_missing: bool = False

    def __post_init__(self):
        if self.fill_missing is not None and self.drop_missing:
            raise ValueError("Choose either fill_missing or drop_missing, not both.")
        if self.fill_missing == "":
            raise ValueError("fill_missing must be nonempty.")


@dataclass
class CleanResult:
    headers: list[str]
    rows: list[list[str]]
    report: dict


def _table(headers: Sequence[str], rows: Iterable[Sequence[str]]):
    headers = list(headers)
    if not headers or not all(isinstance(h, str) for h in headers):
        raise ValueError("A table needs at least one text header.")
    data = []
    for i, row in enumerate(rows, 2):
        row = list(row)
        if len(row) != len(headers):
            raise ValueError(f"Row {i} has {len(row)} cells; expected {len(headers)}.")
        if not all(isinstance(v, str) for v in row):
            raise ValueError(f"Row {i} contains non-text cells.")
        data.append(row)
    return headers, data


def _profile(headers, rows):
    return {
        "rows": len(rows),
        "columns": [
            {"index": i, "name": name, "missing": sum(r[i] == "" for r in rows),
             "distinct_nonempty": len({r[i] for r in rows if r[i] != ""})}
            for i, name in enumerate(headers)
        ],
        "duplicate_rows": len(rows) - len({tuple(row) for row in rows}),
    }


def profile_table(headers: Sequence[str], rows: Iterable[Sequence[str]]) -> dict:
    """Count blanks, distinct nonblank values, and extra exact duplicates."""
    return _profile(*_table(headers, rows))


def _headers(headers):
    result, used = [], set()
    for old in headers:
        base = re.sub(r"[^\w]+", "_", old.strip().lower()).strip("_") or "column"
        name = base
        suffix = 2
        while name in used:
            name = f"{base}_{suffix}"
            suffix += 1
        used.add(name)
        result.append(name)
    return result


def clean_table(headers: Sequence[str], rows: Iterable[Sequence[str]],
                options: CleanOptions | None = None) -> CleanResult:
    """Return new data and an aggregate audit report; never mutate inputs."""
    options = options or CleanOptions()
    headers, data = _table(headers, rows)
    before = _profile(headers, data)
    names = _headers(headers) if options.normalize_headers else list(headers)
    tokens = {(v.strip() if options.trim else v).casefold() for v in options.missing_tokens}
    counts = dict(trimmed_cells=0, missing_tokens_replaced=0, empty_rows_removed=0,
                  incomplete_rows_removed=0, missing_cells_filled=0, duplicates_removed=0)
    seen, cleaned = set(), []
    for row in data:
        current = []
        for value in row:
            normalized = value.strip() if options.trim else value
            counts["trimmed_cells"] += normalized != value
            if normalized != "" and normalized.casefold() in tokens:
                normalized = ""
                counts["missing_tokens_replaced"] += 1
            current.append(normalized)
        if options.drop_empty and all(v == "" for v in current):
            counts["empty_rows_removed"] += 1
            continue
        if options.drop_missing and "" in current:
            counts["incomplete_rows_removed"] += 1
            continue
        if options.fill_missing is not None:
            counts["missing_cells_filled"] += current.count("")
            current = [options.fill_missing if v == "" else v for v in current]
        key = tuple(current)
        if options.deduplicate and key in seen:
            counts["duplicates_removed"] += 1
            continue
        if options.deduplicate:
            seen.add(key)
        cleaned.append(current)
    return CleanResult(names, cleaned, {
        "before": before, "after": _profile(names, cleaned), "changes": counts,
        "header_mapping": [{"index": i, "from": old, "to": new}
                           for i, (old, new) in enumerate(zip(headers, names))],
    })
