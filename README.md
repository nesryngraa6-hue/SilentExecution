# Silent Execution

Mini-project P4, Computer Security (3LI, ESSTHS, 2026/2027).

A working Python calculator from which a **simulated** ransomware incident can be replayed on demand, using fictional data only.

## Objective
Understand the effects of ransomware: data categories read, files made unavailable, restoration, and how a timestamped journal proves what happened.

## Features
- Calculator: `+ - * /`, parentheses and decimals, without `eval`.
- Fictional browser profile: credentials, cookies and history, with the number of entries processed per category.
- In-memory registry of virtual files (`Available` / `Blocked`).
- Run the incident, block or restore one file, restore all, reset.
- Counters before and after the incident, and current counters.
- Journal: time, action, fictional ID, state before and after, result.

## Installation
Requires Python 3 with Tkinter (included by default in the python.org Windows installer). No external packages.

Download or clone this repository, then open a terminal in the project folder.

## Execution
    python main.py          # application
    python -m unittest -v   # 6 automated tests
    python demo.py          # replay the scenarios and print their journals

## Project structure
    main.py              entry point
    app/calculator.py    safe arithmetic evaluator
    app/engine.py        virtual registry, journal, incident and restoration
    app/gui.py           calculator and simulation window (Tkinter)
    scenarios/           fictional data (JSON)
    tests/test_p4.py     automated tests
    demo.py              reproducible console replay
    logs/sample_journal.log   example of a timestamped journal

## Test scenarios
In the calculator, click **Open incident simulation**, then choose a scenario. Changing the scenario or clicking **Reset scenario** restores the initial state and clears the journal.

| Scenario | Steps | Expected result |
|---|---|---|
| 1. Full profile | Run incident, Restore all | Entries: 2 credentials, 3 cookies, 4 history. Blocked: 0 → 4 → 0 |
| 2. Profile without cookies | Run incident, Restore all | Entries: 2 credentials, **0 cookies**, 4 history. Blocked: 0 → 2 → 0. Journal shows `ABSENT` |
| 3. F01 blocked twice | Select F01, Block, Block, Restore (do **not** run the incident) | Blocked: 1 → 1 → 0. 3 attempts, 2 real state changes |

### Analysis: do two blocking attempts mean two unavailable files?
No. Both attempts target the same ID, `F01`. The first changes `Available -> Blocked`; the second finds it already `Blocked` (`NO_CHANGE`). Only **one distinct file** became unavailable. The counter is computed from the current state of each file (`Simulation.counts`), not incremented on each attempt.

## Example of a dated journal (scenario 3)
    2026-12-28T11:24:18.805 | BLOCK_FILE | F01 | Available -> Blocked | SUCCESS
    2026-12-28T11:24:18.805 | BLOCK_FILE | F01 | Blocked -> Blocked | NO_CHANGE
    2026-12-28T11:24:18.805 | RESTORE_FILE | F01 | Blocked -> Available | SUCCESS

The last line proves the return to the initial state. All scenarios are in `logs/sample_journal.log`.

## Adding an unseen scenario
Copy a JSON file in `scenarios/`, edit it, then close and reopen the simulation window. A profile category may be omitted or left empty; file IDs must be unique.

    {
      "name": "Without history",
      "profile": {"credentials": ["demo / FakePass"], "cookies": ["theme=dark"]},
      "files": [{"id": "F20", "name": "report.txt"}]
    }

## Safety limitations
- Nothing is encrypted, renamed, deleted or sent over a network.
- Virtual files are only names and states in memory. The application reads only its own scenario JSON files and writes no files.
- No access to a real browser, its passwords, cookies or history.
- It does not reproduce real ransomware techniques (encryption, spreading, persistence) and is not a detection tool.
- The journal is kept in memory and is lost when the window is reset or closed.

## AI assistance declaration
This project was developed with the help of an AI assistant, **Claude (Anthropic)**. Claude analysed the assignment and produced the source code, automated tests, sample data, demonstration script and this README, following my instructions. I ran the application and the six tests on my Windows computer.
