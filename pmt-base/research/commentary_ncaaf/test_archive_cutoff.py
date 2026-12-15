import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run_experiment


class ArchiveCutoffTests(unittest.TestCase):
    def test_archive_files_excludes_dates_after_study_cutoff(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            orderflow = Path(temporary_directory)
            for filename in (
                "COMMENTARY_20261003.jsonl",
                "COMMENTARY_20261027.jsonl",
                "COMMENTARY_20261028.jsonl",
                "KALSHI_PLAYS_20261027.jsonl",
                "OTHER_20261027.jsonl",
            ):
                (orderflow / filename).touch()

            original_orderflow = run_experiment.ORDERFLOW
            try:
                run_experiment.ORDERFLOW = orderflow
                self.assertEqual(
                    [path.name for path in run_experiment.archive_files("COMMENTARY")],
                    ["COMMENTARY_20261003.jsonl", "COMMENTARY_20261027.jsonl"],
                )
                self.assertEqual(
                    [path.name for path in run_experiment.archive_files("KALSHI_PLAYS")],
                    ["KALSHI_PLAYS_20261027.jsonl"],
                )
            finally:
                run_experiment.ORDERFLOW = original_orderflow


if __name__ == "__main__":
    unittest.main()
