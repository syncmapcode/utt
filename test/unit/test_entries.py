import datetime
import unittest

from utt.components.entries import _parse_log
from utt.components.entry_parser import EntryParser
from utt.exceptions import UttError


def parse(lines):
    """Parse a list of raw log lines into entries, as the reader would."""
    numbered = list(enumerate(lines, 1))
    return list(_parse_log(numbered, EntryParser()))


class CommentLines(unittest.TestCase):
    def test_hash_lines_are_skipped(self):
        entries = parse(
            [
                "# a standalone comment",
                "2014-03-23 09:00 hello",
                "   # indented comment",
                "2014-03-23 17:00 work",
                "#no space after hash",
            ]
        )
        self.assertEqual([e.name for e in entries], ["hello", "work"])

    def test_comment_only_file_yields_nothing(self):
        self.assertEqual(parse(["# just a note", "", "  # another"]), [])

    def test_comment_between_entries_preserves_order_check(self):
        # A comment line must not interfere with the chronological-order check
        # applied to real entries around it.
        with self.assertRaises(UttError):
            parse(
                [
                    "2014-03-23 17:00 work",
                    "# note",
                    "2014-03-23 09:00 hello",
                ]
            )

    def test_inline_comment_still_attaches_to_entry(self):
        (entry,) = parse(["2014-03-23 09:00 work  # inline note"])
        self.assertEqual(entry.name, "work")
        self.assertEqual(entry.comment, "inline note")
        self.assertEqual(entry.datetime, datetime.datetime(2014, 3, 23, 9, 0))

    def test_invalid_non_comment_line_still_raises(self):
        with self.assertRaises(UttError):
            parse(["2014-03-23 An activity"])


if __name__ == "__main__":
    unittest.main()
