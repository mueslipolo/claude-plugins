"""Tests of align_md_tables.py, standard library only: `python3 -m unittest discover plugins/md-tables/tests`."""

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import align_md_tables as tables  # noqa: E402

RAGGED = "Intro.\n\n| Name | What |\n|---|---|\n| a | the first |\n| longer name | b |\n\nAfter.\n"
ALIGNED = (
    "Intro.\n\n"
    "| Name        | What      |\n"
    "| ----------- | --------- |\n"
    "| a           | the first |\n"
    "| longer name | b         |\n\n"
    "After.\n"
)


class Align(unittest.TestCase):
    def test_a_ragged_table_is_padded_to_its_widest_cell(self):
        self.assertEqual(tables.align(RAGGED), ALIGNED)

    def test_an_aligned_table_is_left_as_it_is(self):
        self.assertEqual(tables.align(ALIGNED), ALIGNED)
        self.assertEqual(tables.misaligned(ALIGNED), [])

    def test_misaligned_names_the_first_line_of_each_bad_table(self):
        self.assertEqual(tables.misaligned(RAGGED), [3])
        self.assertEqual(tables.misaligned(RAGGED + "\n" + RAGGED), [3, 12])

    def test_alignment_colons_are_kept_and_honoured(self):
        text = "| n | x |\n|--:|:-:|\n| 10 | ab |\n| 7 | c |\n"
        self.assertEqual(tables.align(text), "|  n |  x  |\n| -: | :-: |\n| 10 |  ab |\n|  7 |  c  |\n")

    def test_an_escaped_pipe_stays_inside_its_cell(self):
        text = "| code | meaning |\n|---|---|\n| `a\\|b` | either |\n"
        self.assertEqual(tables.align(text),
                         "| code   | meaning |\n| ------ | ------- |\n| `a\\|b` | either  |\n")

    def test_wide_characters_count_by_display_width(self):
        text = "| k | v |\n|---|---|\n| 日本 | x |\n| é | y |\n"
        self.assertEqual(tables.align(text), "| k    | v |\n| ---- | - |\n| 日本 | x |\n| é    | y |\n")

    def test_a_row_with_fewer_cells_is_completed(self):
        text = "| a | b | c |\n|---|---|---|\n| 1 |\n"
        self.assertEqual(tables.align(text), "| a | b | c |\n| - | - | - |\n| 1 |   |   |\n")

    def test_a_table_in_a_list_item_keeps_its_indent(self):
        text = "- item\n\n  | a | b |\n  |---|---|\n  | long | x |\n"
        self.assertEqual(tables.align(text), "- item\n\n  | a    | b |\n  | ---- | - |\n  | long | x |\n")

    def test_fenced_code_and_prose_with_pipes_are_left_alone(self):
        text = "```\n| a | b |\n|---|---|\n| long | x |\n```\n\nA | not | a table.\n"
        self.assertEqual(tables.align(text), text)
        self.assertEqual(tables.misaligned(text), [])

    def test_lines_starting_with_a_pipe_without_a_delimiter_row_are_not_a_table(self):
        text = "| just a line\n| and another |\n"
        self.assertEqual(tables.align(text), text)

    def test_a_table_ends_at_the_first_line_without_a_leading_pipe(self):
        text = "| a | b |\n|---|---|\n| 1 | 2 |\nnot a row | 3\n"
        self.assertEqual(tables.align(text), "| a | b |\n| - | - |\n| 1 | 2 |\nnot a row | 3\n")

    def test_aligning_twice_changes_nothing_more(self):
        for text in (RAGGED, ALIGNED, "", "no tables here\n"):
            once = tables.align(text)
            self.assertEqual(tables.align(once), once)


class Command(unittest.TestCase):
    def test_check_mode_only_reports_and_the_default_fixes(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "page.md"
            page.write_text(RAGGED)
            out = io.StringIO()
            with redirect_stdout(out):
                self.assertEqual(tables.main(["--check", str(page)]), 1)
            self.assertEqual(page.read_text(), RAGGED)
            self.assertIn(f"{page}:3", out.getvalue())
            self.assertEqual(tables.main([str(page)]), 0)
            self.assertEqual(page.read_text(), ALIGNED)

    def test_the_hook_aligns_the_edited_markdown_file_and_ignores_others(self):
        with tempfile.TemporaryDirectory() as tmp:
            page, other = Path(tmp) / "page.md", Path(tmp) / "notes.txt"
            page.write_text(RAGGED)
            other.write_text(RAGGED)
            for path in (page, other, Path(tmp) / "missing.md"):
                sys.stdin = io.StringIO(json.dumps({"tool_name": "Edit", "tool_input": {"file_path": str(path)}}))
                try:
                    self.assertEqual(tables.main(["--hook"]), 0)
                finally:
                    sys.stdin = sys.__stdin__
            self.assertEqual(page.read_text(), ALIGNED)
            self.assertEqual(other.read_text(), RAGGED)

    def test_the_hook_never_fails_on_bad_input(self):
        sys.stdin = io.StringIO("not json")
        try:
            self.assertEqual(tables.main(["--hook"]), 0)
        finally:
            sys.stdin = sys.__stdin__


if __name__ == "__main__":
    unittest.main()
