"""Replay the test scenarios and print their timestamped journals."""
from pathlib import Path

from app.engine import Simulation

FOLDER = Path(__file__).resolve().parent / "scenarios"

for path in sorted(FOLDER.glob("*.json")):
    sim = Simulation.load(path)
    print(f"=== {sim.name} ===")
    if path.name.startswith("3_"):
        sim.block("F01")
        sim.block("F01")
        sim.restore("F01")
    else:
        sim.run_incident()
        sim.restore_all()
    print(sim.journal_text())
    print(f"Current: {sim.counts()}  {sim.stats()}\n")
