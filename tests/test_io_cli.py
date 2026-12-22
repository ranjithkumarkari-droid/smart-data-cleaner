import contextlib
import importlib.util
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from smart_data_cleaner import read_table, write_table
from smart_data_cleaner.cli import main


class FileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.folder = Path(self.temp.name)

    def test_csv_roundtrip(self):
        path = self.folder / "test.csv"
        rows = [["001", "one,two"], ["002", "line\nnext"], ["003", " café "]]
        write_table(path, ["id", "text"], rows)
        self.assertEqual(read_table(path), (["id", "text"], rows))
        with self.assertRaises(FileExistsError):
            write_table(path, ["id"], [["4"]])

    def test_bom_and_delimiter(self):
        path = self.folder / "semicolon.csv"
        path.write_text("Name;ID\nAda;001\n", encoding="utf-8-sig")
        self.assertEqual(read_table(path, delimiter=";"), (["Name", "ID"], [["Ada", "001"]]))

    def test_ragged_csv(self):
        path = self.folder / "ragged.csv"
        path.write_text("a,b\nx\n", encoding="utf-8")
        with self.assertRaises(ValueError):
            read_table(path)

    def test_blank_record(self):
        path = self.folder / "blank.csv"
        path.write_text("a,b\n\nx,y\n", encoding="utf-8")
        self.assertEqual(read_table(path)[1], [["", ""], ["x", "y"]])

    def test_empty_input(self):
        path = self.folder / "empty.csv"
        path.touch()
        with self.assertRaises(ValueError):
            read_table(path)

    def test_cli_report(self):
        source, output, report = [self.folder / name for name in ("in.csv", "out.csv", "report.json")]
        write_table(source, [" Name ", " ID"], [[" Ada ", "001"], ["Ada", "001"]])
        result = subprocess.run([sys.executable, "-m", "smart_data_cleaner", "clean",
                                 str(source), str(output), "--report", str(report), "--deduplicate"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(read_table(output), (["name", "id"], [["Ada", "001"]]))
        self.assertEqual(json.loads(report.read_text())["changes"]["duplicates_removed"], 1)
        self.assertEqual(len(read_table(source)[1]), 2)

    def test_cli_profile(self):
        source = self.folder / "in.csv"
        write_table(source, ["x"], [[""], ["A"]])
        with contextlib.redirect_stdout(io.StringIO()) as printed:
            self.assertEqual(main(["profile", str(source)]), 0)
        self.assertEqual(json.loads(printed.getvalue())["rows"], 2)

    def test_cli_refuses_input_overwrite(self):
        source = self.folder / "in.csv"
        write_table(source, ["a"], [["x"]])
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit) as exc:
                main(["clean", str(source), str(source), "--force"])
        self.assertEqual(exc.exception.code, 2)
        self.assertEqual(read_table(source)[1], [["x"]])

    def test_cli_refuses_existing_output(self):
        source, output = self.folder / "in.csv", self.folder / "out.csv"
        write_table(source, ["a"], [["x"]])
        write_table(output, ["a"], [["original"]])
        with contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                main(["clean", str(source), str(output)])
        self.assertEqual(read_table(output)[1], [["original"]])

    @unittest.skipUnless(importlib.util.find_spec("openpyxl"), "Excel extra not installed")
    def test_excel_roundtrip(self):
        import openpyxl
        path = self.folder / "test.xlsx"
        write_table(path, ["id", "formula_like"], [["001", "=1+1"], ["002", ""]])
        self.assertEqual(read_table(path), (["id", "formula_like"], [["001", "=1+1"], ["002", ""]]))
        book = openpyxl.load_workbook(path)
        try:
            self.assertEqual(book.active["B2"].data_type, "s")
        finally:
            book.close()

    @unittest.skipUnless(importlib.util.find_spec("openpyxl"), "Excel extra not installed")
    def test_excel_sheet_selection(self):
        import openpyxl
        path = self.folder / "sheets.xlsx"
        book = openpyxl.Workbook()
        book.active.append(["first"])
        sheet = book.create_sheet("second")
        sheet.append(["id", "amount"])
        sheet.append([123, 7])
        book.save(path)
        book.close()
        self.assertEqual(read_table(path, sheet="second"), (["id", "amount"], [["123", "7"]]))
        with self.assertRaises(ValueError):
            read_table(path, sheet="missing")
