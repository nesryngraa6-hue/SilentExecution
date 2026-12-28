"""In-memory ransomware simulation. Nothing here touches real user files."""
import json
from datetime import datetime

AVAILABLE, BLOCKED = "Available", "Blocked"
CATEGORIES = ("credentials", "cookies", "history")


class Simulation:
    def __init__(self, scenario):
        self.name = scenario["name"]
        # A missing category is valid: it simply has no entries.
        self.profile = {c: scenario.get("profile", {}).get(c, []) for c in CATEGORIES}
        ids = [f["id"] for f in scenario["files"]]
        if len(ids) != len(set(ids)):
            raise ValueError("Duplicate file ID in scenario")
        self.files = {f["id"]: {"name": f["name"], "state": AVAILABLE} for f in scenario["files"]}
        self.journal = []
        self.before = self.after = None

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as handle:
            return cls(json.load(handle))

    def log(self, action, item_id, result, before="-", after="-"):
        self.journal.append({
            "time": datetime.now().isoformat(timespec="milliseconds"),
            "action": action, "id": item_id,
            "before": before, "after": after, "result": result,
        })

    def counts(self):
        # Counts distinct files by their current state, never attempts.
        blocked = sum(f["state"] == BLOCKED for f in self.files.values())
        return {"total": len(self.files), "available": len(self.files) - blocked, "blocked": blocked}

    def _change(self, action, file_id, target):
        item = self.files.get(file_id)
        if item is None:
            self.log(action, file_id, "NOT_FOUND")
            return False
        old = item["state"]
        item["state"] = target
        self.log(action, file_id, "SUCCESS" if old != target else "NO_CHANGE", old, target)
        return old != target

    def block(self, file_id):
        return self._change("BLOCK_FILE", file_id, BLOCKED)

    def restore(self, file_id):
        return self._change("RESTORE_FILE", file_id, AVAILABLE)

    def read_profile(self):
        processed = {}
        for category, entries in self.profile.items():
            processed[category] = len(entries)
            result = f"{len(entries)} entries processed" if entries else "ABSENT (0 entries)"
            self.log("READ_PROFILE", category, result)
        return processed

    def run_incident(self):
        self.before = self.counts()
        self.log("INCIDENT_STARTED", "-", "SUCCESS")
        processed = self.read_profile()
        for file_id in self.files:
            self.block(file_id)
        self.after = self.counts()
        self.log("INCIDENT_COMPLETED", "-", f"{self.after['blocked']} files blocked")
        return processed

    def restore_all(self):
        for file_id, item in list(self.files.items()):
            if item["state"] == BLOCKED:
                self.restore(file_id)
        state = "INITIAL_STATE" if self.counts()["blocked"] == 0 else "INCOMPLETE"
        self.log("RESTORE_COMPLETED", "-", state)

    def stats(self):
        attempts = [e for e in self.journal if e["action"] in ("BLOCK_FILE", "RESTORE_FILE")]
        return {"attempts": len(attempts),
                "state_changes": sum(e["result"] == "SUCCESS" for e in attempts)}

    def journal_text(self):
        return "\n".join(
            f"{e['time']} | {e['action']} | {e['id']} | {e['before']} -> {e['after']} | {e['result']}"
            for e in self.journal)
