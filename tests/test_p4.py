import unittest
from pathlib import Path

from app.calculator import calculate
from app.engine import Simulation

FOLDER = Path(__file__).resolve().parent.parent / "scenarios"


def load(name):
    return Simulation.load(FOLDER / name)


class CalculatorTests(unittest.TestCase):
    def test_operations(self):
        self.assertEqual(calculate("(2+3)*4-6/2"), "17")
        self.assertEqual(calculate("0.1+0.2"), "0.3")

    def test_invalid_input(self):
        for text in ("1/0", "", "2+", "__import__('os')", "2**9999"):
            self.assertEqual(calculate(text), "Error", text)


class SimulationTests(unittest.TestCase):
    def test_full_profile(self):
        sim = load("1_full_profile.json")
        self.assertEqual(sim.run_incident(), {"credentials": 2, "cookies": 3, "history": 4})
        self.assertEqual(sim.before["blocked"], 0)
        self.assertEqual(sim.after["blocked"], 4)

    def test_missing_category_and_restoration(self):
        sim = load("2_missing_cookies.json")
        initial = {i: f["state"] for i, f in sim.files.items()}
        self.assertEqual(sim.run_incident(), {"credentials": 2, "cookies": 0, "history": 4})
        sim.restore_all()
        self.assertEqual({i: f["state"] for i, f in sim.files.items()}, initial)
        restored = [e["id"] for e in sim.journal
                    if e["action"] == "RESTORE_FILE" and e["result"] == "SUCCESS"]
        self.assertEqual(restored, ["F10", "F11"])
        self.assertEqual(sim.journal[-1]["result"], "INITIAL_STATE")

    def test_f01_blocked_twice_then_restored(self):
        sim = load("3_f01_double_block.json")
        seen = []
        for operation in (sim.block, sim.block, sim.restore):
            operation("F01")
            seen.append((sim.files["F01"]["state"], sim.counts()["blocked"]))
        self.assertEqual(seen, [("Blocked", 1), ("Blocked", 1), ("Available", 0)])
        self.assertEqual(sim.stats(), {"attempts": 3, "state_changes": 2})
        self.assertEqual([e["result"] for e in sim.journal], ["SUCCESS", "NO_CHANGE", "SUCCESS"])

    def test_unknown_and_duplicate_ids(self):
        sim = load("1_full_profile.json")
        self.assertFalse(sim.block("F99"))
        self.assertEqual(sim.journal[-1]["result"], "NOT_FOUND")
        with self.assertRaises(ValueError):
            Simulation({"name": "x", "files": [{"id": "A", "name": "a"}] * 2})


if __name__ == "__main__":
    unittest.main()
