import tempfile
import unittest
from pathlib import Path

from gui import format_lineup, optimize_meet


class OptimizerGuiTests(unittest.TestCase):
    def write_csv(self, name, content):
        temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)
        path = Path(temp_dir.name) / name
        path.write_text(content, encoding="utf-8")
        return path

    def write_meet(self, content):
        return self.write_csv("meet.csv", content)

    def test_optimization_displays_final_lineup_and_penalty(self):
        meet_path = self.write_meet(
            "max_events,1\n"
            "swimmer,50 FR\n"
            "spots,1\n"
            "A,3\n"
            "B,0\n"
        )

        result = optimize_meet(meet_path)

        self.assertIn("Final lineup:", result)
        self.assertIn("50 FR", result)
        self.assertIn("B(0)", result)
        self.assertIn("Total penalty: 0", result)
        self.assertIn("All hard constraints satisfied: True", result)

    def test_rankings_csv_is_applied(self):
        meet_path = self.write_meet(
            "max_events,1\n"
            "swimmer,50 FR\n"
            "spots,1\n"
            "A,9\n"
            "B,0\n"
        )
        rankings_path = self.write_csv(
            "rankings.csv",
            "swimmer,event,rank\nA,50 FR,1\nB,50 FR,2\n",
        )

        result = optimize_meet(meet_path, rankings_path)

        self.assertIn("Applied rank penalties to 2 swimmer-event entries.", result)
        self.assertIn("A(0)", result)
        self.assertIn("Total penalty: 0", result)

    def test_infeasible_meet_displays_eligibility_problem(self):
        meet_path = self.write_meet(
            "max_events,1\n"
            "swimmer,50 FR\n"
            "spots,2\n"
            "A,0\n"
        )

        result = optimize_meet(meet_path)

        self.assertIn("No valid lineup exists.", result)
        self.assertIn("50 FR needs 2 swimmers but only 1 can swim it: A", result)

    def test_relay_format_labels_teams(self):
        meet = {
            "events": {"200 FR Relay": 4},
            "swimmers": {
                "A": {"200 FR Relay": 3},
                "B": {"200 FR Relay": 0},
                "C": {"200 FR Relay": 2},
                "D": {"200 FR Relay": 1},
            },
            "max_events": 1,
            "injuries": {},
        }
        lineup = {
            "200 FR Relay #1": "A",
            "200 FR Relay #2": "B",
            "200 FR Relay #3": "C",
            "200 FR Relay #4": "D",
        }

        result = format_lineup(meet, lineup)

        self.assertIn("200 FR Relay A", result)
        self.assertIn("B(0)  D(1)  C(2)  A(3)", result)


if __name__ == "__main__":
    unittest.main()
