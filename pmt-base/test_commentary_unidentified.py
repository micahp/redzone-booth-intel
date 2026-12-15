"""Unidentified commentary is kept, in its own file, and never written as a match's commentary."""
import json
import pathlib
import tempfile
import unittest

import commentary_ingest as ci


class KeepUnidentified(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._orig = ci.OUT
        ci.OUT = pathlib.Path(self._tmp.name)

    def tearDown(self):
        ci.OUT = self._orig
        self._tmp.cleanup()

    def files(self):
        return sorted(p.name for p in ci.OUT.iterdir())

    def test_line_is_kept_with_its_full_text(self):
        text = "Naomi's doing far better at plus eight, her 22 winners against 14 on four sets"
        ci.keep_unidentified(text, "tennis", "iptv:TennisChannel2", day="20261009")
        rows = [json.loads(l) for l in (ci.OUT / "UNIDENTIFIED_COMMENTARY_20261009.jsonl").open()]
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["text"], text)

    def test_row_has_no_game_and_is_marked_unidentified(self):
        row = ci.keep_unidentified("some line", "tennis", "iptv:TennisChannel2", day="20261009")
        self.assertIsNone(row["game"])
        self.assertIsNone(row["sport"])
        self.assertFalse(row["identified"])
        self.assertEqual(row["declared_sport"], "tennis")

    def test_never_written_to_the_match_commentary_file(self):
        ci.keep_unidentified("some line", "tennis", "iptv:TennisChannel2", day="20261009")
        self.assertNotIn("COMMENTARY_20261009.jsonl", self.files())
        self.assertIn("UNIDENTIFIED_COMMENTARY_20261009.jsonl", self.files())

    def test_appends_and_does_not_overwrite(self):
        ci.keep_unidentified("first", "tennis", "x", day="20261009")
        ci.keep_unidentified("second", "tennis", "x", day="20261009")
        rows = [json.loads(l) for l in (ci.OUT / "UNIDENTIFIED_COMMENTARY_20261009.jsonl").open()]
        self.assertEqual([r["text"] for r in rows], ["first", "second"])

    def test_prefix_does_not_match_the_reader_glob(self):
        # desk_snapshot, watch_live and live_event_feed open COMMENTARY_<day>.jsonl by exact name.
        self.assertFalse(ci.UNIDENTIFIED_PREFIX.startswith("COMMENTARY_"))


if __name__ == "__main__":
    unittest.main()
