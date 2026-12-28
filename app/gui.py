"""Tkinter interface: a calculator that opens the simulation on demand."""
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from app.calculator import calculate
from app.engine import Simulation

SCENARIOS = Path(__file__).resolve().parent.parent / "scenarios"
BG, PANEL, TEXT, ACCENT, ALERT = "#14202e", "#203247", "#eef4fa", "#38b6a5", "#e8793a"


def button(parent, text, command, color=PANEL):
    return tk.Button(parent, text=text, command=command, bg=color, fg=TEXT,
                     activebackground=ACCENT, relief="flat", padx=10, pady=8,
                     font=("Segoe UI", 11))


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculator")
        self.configure(bg=BG, padx=12, pady=12)
        self.resizable(False, False)
        self.window = None
        self.display = tk.Entry(self, font=("Consolas", 22), justify="right", width=18,
                                bg=PANEL, fg=TEXT, insertbackground=TEXT, relief="flat")
        self.display.grid(row=0, column=0, columnspan=4, sticky="ew", pady=(0, 10), ipady=8)
        self.display.bind("<Return>", lambda _e: self.press("="))
        self.display.focus()
        for i, key in enumerate("C ( ) / 7 8 9 * 4 5 6 - 1 2 3 + 0 . ⌫ =".split()):
            button(self, key, lambda k=key: self.press(k), ACCENT if key == "=" else PANEL).grid(
                row=1 + i // 4, column=i % 4, sticky="ew", padx=2, pady=2)
        button(self, "Open incident simulation", self.open_simulation, ALERT).grid(
            row=6, column=0, columnspan=4, sticky="ew", pady=(10, 0))

    def press(self, key):
        text = self.display.get()
        if key == "=":
            text = calculate(text)
        elif key == "C":
            text = ""
        elif key == "⌫":
            text = text[:-1]
        else:
            text = ("" if text == "Error" else text) + key
        self.display.delete(0, "end")
        self.display.insert(0, text)

    def open_simulation(self):
        if self.window and self.window.winfo_exists():
            self.window.lift()
        else:
            self.window = SimulationWindow(self)


class SimulationWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Silent Execution: ransomware simulation (fictional data only)")
        self.configure(bg=BG, padx=12, pady=12)
        self.geometry("980x560")
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT, rowheight=26)
        style.configure("TNotebook", background=BG)

        top = tk.Frame(self, bg=BG)
        top.pack(fill="x")
        tk.Label(top, text="Scenario", bg=BG, fg=TEXT).pack(side="left")
        names = sorted(p.name for p in SCENARIOS.glob("*.json"))
        self.choice = ttk.Combobox(top, values=names, state="readonly", width=32)
        self.choice.current(0)
        self.choice.pack(side="left", padx=8)
        self.choice.bind("<<ComboboxSelected>>", lambda _e: self.reset())

        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", pady=8)
        for text, command, color in (
                ("Run incident", self.run, ALERT), ("Block selected", lambda: self.act("block"), PANEL),
                ("Restore selected", lambda: self.act("restore"), PANEL),
                ("Restore all", self.restore_all, ACCENT), ("Reset scenario", self.reset, PANEL)):
            button(bar, text, command, color).pack(side="left", padx=(0, 6))

        self.summary = tk.Label(self, bg=PANEL, fg=TEXT, justify="left", anchor="w",
                                font=("Consolas", 11), padx=10, pady=8)
        self.summary.pack(fill="x")
        tabs = ttk.Notebook(self)
        tabs.pack(fill="both", expand=True, pady=(8, 0))
        self.files = self.table(tabs, "Virtual files", ("ID", "Name", "State"))
        self.profile = self.table(tabs, "Fictional profile", ("Category", "Entry"))
        self.journal = self.table(tabs, "Activity log",
                                  ("Time", "Action", "ID", "Before", "After", "Result"))
        self.files.tag_configure("Blocked", foreground=ALERT)
        self.reset()

    def table(self, tabs, title, columns):
        frame = tk.Frame(tabs, bg=BG)
        tabs.add(frame, text=title)
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        for column in columns:
            tree.heading(column, text=column)
            tree.column(column, width=190 if column in ("Time", "Result", "Entry", "Name") else 120)
        scroll = ttk.Scrollbar(frame, command=tree.yview)
        tree.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        tree.pack(fill="both", expand=True)
        return tree

    def reset(self):
        try:
            self.sim = Simulation.load(SCENARIOS / self.choice.get())
        except (OSError, ValueError, KeyError, TypeError) as error:
            self.sim = Simulation({"name": "Invalid scenario", "files": []})
            messagebox.showerror("Cannot load scenario", str(error), parent=self)
        self.processed = None
        self.refresh()

    def run(self):
        self.processed = self.sim.run_incident()
        self.refresh()
        detail = "\n".join(f"{name}: {count}" for name, count in self.processed.items())
        messagebox.showinfo("Simulation complete",
                            f"Entries processed\n{detail}\n\nBlocked files: {self.sim.after['blocked']}",
                            parent=self)

    def act(self, operation):
        selected = self.files.selection()
        if not selected:
            messagebox.showwarning("No file selected", "Select a file first.", parent=self)
            return
        getattr(self.sim, operation)(selected[0])
        self.refresh()

    def restore_all(self):
        self.sim.restore_all()
        self.refresh()

    def refresh(self):
        sim = self.sim
        selected = self.files.selection()
        for tree in (self.files, self.profile, self.journal):
            tree.delete(*tree.get_children())
        for file_id, item in sim.files.items():
            self.files.insert("", "end", iid=file_id, tags=(item["state"],),
                              values=(file_id, item["name"], item["state"]))
        self.files.selection_set([i for i in selected if i in sim.files])
        for category, entries in sim.profile.items():
            for entry in entries or ["(category absent)"]:
                self.profile.insert("", "end", values=(category, entry))
        for e in sim.journal:
            self.journal.insert("", "end", values=[e[k] for k in
                                ("time", "action", "id", "before", "after", "result")])

        def show(c):
            return "not run yet" if c is None else f"{c['available']} available, {c['blocked']} blocked"
        entries = ("not run yet" if self.processed is None else
                   ", ".join(f"{k}: {v}" for k, v in self.processed.items()))
        stats = sim.stats()
        self.summary.config(text=(
            f"Before incident: {show(sim.before)}\nAfter incident:  {show(sim.after)}\n"
            f"Current:         {show(sim.counts())}\nEntries processed: {entries}\n"
            f"Attempts: {stats['attempts']}   Real state changes: {stats['state_changes']}"))
