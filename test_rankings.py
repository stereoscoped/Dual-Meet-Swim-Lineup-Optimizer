import tempfile
import unittest
from pathlib import Path

from constraint import BacktrackingSolver
from lineup import Lineup
from rankings import apply_rankings, load_rankings


class LoadRankingsTests(unittest.TestCase):
    def write_csv(self, content):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        path = Path(temp_dir.name) / "rankings.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_loads_rankings_and_converts_bom_headers(self):
        path = self.write_csv(
            "\ufeffSwimmer, Event, Rank, Time\nMatthew,50 FR,1,20.00\nStefano,50 FR,3,21.00\n"
        )

        self.assertEqual(
            load_rankings(path),
            {("Matthew", "50 FR"): 1, ("Stefano", "50 FR"): 3},
        )

    def test_rejects_duplicate_swimmer_event_rows(self):
        path = self.write_csv(
            "swimmer,event,rank\nMatthew,50 FR,1\nMatthew,50 FR,2\n"
        )

        with self.assertRaisesRegex(ValueError, "duplicates"):
            load_rankings(path)

    def test_rejects_nonpositive_rank(self):
        path = self.write_csv("swimmer,event,rank\nMatthew,50 FR,0\n")

        with self.assertRaisesRegex(ValueError, "positive whole number"):
            load_rankings(path)


class ApplyRankingsTests(unittest.TestCase):
    def test_replaces_penalties_and_preserves_injuries(self):
        meet = {
            "events": {"50 FR": 2, "100 BK": 1},
            "swimmers": {
                "Matthew": {"50 FR": 9, "100 BK": 4},
                "Stefano": {"50 FR": 2, "100 BK": 3},
            },
            "injuries": {"Stefano": ["100 BK"]},
        }

        applied, skipped_injured = apply_rankings(
            meet,
            {
                ("Matthew", "50 FR"): 1,
                ("Stefano", "50 FR"): 3,
                ("Stefano", "100 BK"): 2,
            },
        )

        self.assertEqual((applied, skipped_injured), (2, 1))
        self.assertEqual(meet["swimmers"]["Matthew"], {"50 FR": 0})
        self.assertEqual(meet["swimmers"]["Stefano"], {"50 FR": 2, "100 BK": 0})

    def test_rejects_rankings_outside_meet(self):
        meet = {
            "events": {"50 FR": 1},
            "swimmers": {"Matthew": {"50 FR": 7}},
            "injuries": {},
        }

        with self.assertRaisesRegex(ValueError, "do not match the meet"):
            apply_rankings(meet, {("Unknown", "100 BK"): 1})

    def test_incomplete_rankings_return_no_lineup(self):
        meet = {
            "max_events": 1,
            "events": {"50 FR": 2},
            "swimmers": {"Matthew": {"50 FR": 9}},
            "injuries": {},
        }
        apply_rankings(meet, {("Matthew", "50 FR"): 1})

        self.assertEqual(Lineup(meet, BacktrackingSolver(forwardcheck=True)), [])
