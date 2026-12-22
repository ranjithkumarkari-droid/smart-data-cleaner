import unittest
from smart_data_cleaner import CleanOptions, clean_table, profile_table


class CoreTests(unittest.TestCase):
    def test_normalization_and_collision(self):
        result = clean_table(["Full Name", "full-name", "", "full_name_2"],
                             [["  Ada ", "X", "", "001"]])
        self.assertEqual(result.headers, ["full_name", "full_name_2", "column", "full_name_2_2"])
        self.assertEqual(result.rows, [["Ada", "X", "", "001"]])
        self.assertEqual(result.report["changes"]["trimmed_cells"], 1)

    def test_missing_and_duplicates(self):
        rows = [[" A ", "NA"], ["A", ""], ["", ""], ["B", "Keep"]]
        result = clean_table(["name", "value"], rows,
                             CleanOptions(missing_tokens=("na",), fill_missing="Unknown", deduplicate=True))
        self.assertEqual(result.rows, [["A", "Unknown"], ["B", "Keep"]])
        self.assertEqual(result.report["changes"], dict(trimmed_cells=1, missing_tokens_replaced=1,
                         empty_rows_removed=1, incomplete_rows_removed=0, missing_cells_filled=2,
                         duplicates_removed=1))
        self.assertEqual(rows[0], [" A ", "NA"])

    def test_drop_missing(self):
        result = clean_table(["a", "b"], [["", "x"], ["y", "z"]],
                             CleanOptions(drop_missing=True))
        self.assertEqual(result.rows, [["y", "z"]])

    def test_default_preserves_tokens_and_duplicates(self):
        result = clean_table(["id"], [["NA"], ["NA"], ["0001"]])
        self.assertEqual(result.rows, [["NA"], ["NA"], ["0001"]])

    def test_disable_transformations(self):
        result = clean_table([" A "], [["  "], [""]],
                             CleanOptions(trim=False, normalize_headers=False, drop_empty=False))
        self.assertEqual(result.headers, [" A "])
        self.assertEqual(result.rows, [["  "], [""]])

    def test_profile(self):
        self.assertEqual(profile_table(["x"], [[""], ["a"], ["a"]]),
                         {"rows": 3, "columns": [{"index": 0, "name": "x",
                            "missing": 1, "distinct_nonempty": 1}], "duplicate_rows": 1})

    def test_bad_table(self):
        for headers, rows in [([], []), (["a"], [["a", "b"]]), (["a"], [[1]])]:
            with self.subTest(headers=headers, rows=rows):
                with self.assertRaises(ValueError):
                    clean_table(headers, rows)

    def test_conflicting_options(self):
        with self.assertRaises(ValueError):
            CleanOptions(fill_missing="X", drop_missing=True)

    def test_header_only(self):
        result = clean_table(["Name"], [])
        self.assertEqual(result.headers, ["name"])
        self.assertEqual(result.rows, [])
        self.assertEqual(result.report["after"]["rows"], 0)
