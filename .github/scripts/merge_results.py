"""Add one run's results on top of the newest results already in the repository.

Usage: python3 .github/scripts/merge_results.py <dir with latest.json and history_line.jsonl>

- history.jsonl: the run's line is added (once) and lines are kept in date order.
- latest.json:   replaced only if this run is newer than the one already saved.
"""
import json
import os
import shutil
import sys

new_dir = sys.argv[1]
results = "results"
os.makedirs(results, exist_ok=True)

# history.jsonl
hist_path = os.path.join(results, "history.jsonl")
lines = []
if os.path.exists(hist_path):
    with open(hist_path) as f:
        lines = [l.rstrip("\n") for l in f if l.strip()]
with open(os.path.join(new_dir, "history_line.jsonl")) as f:
    new_line = f.read().strip()
new_at = json.loads(new_line)["checked_at"]
if all(json.loads(l)["checked_at"] != new_at for l in lines):
    lines.append(new_line)
lines.sort(key=lambda l: json.loads(l)["checked_at"])  # stable: old order kept for ties
with open(hist_path, "w") as f:
    f.write("\n".join(lines) + "\n")

# latest.json
latest_path = os.path.join(results, "latest.json")
new_latest = os.path.join(new_dir, "latest.json")
with open(new_latest) as f:
    new_checked = json.load(f)["checked_at"]
current_checked = ""
if os.path.exists(latest_path):
    with open(latest_path) as f:
        current_checked = json.load(f).get("checked_at", "")
if new_checked > current_checked:
    shutil.copyfile(new_latest, latest_path)
    print(f"latest.json updated to {new_checked}")
else:
    print(f"latest.json kept at {current_checked} (this run, {new_checked}, is older)")
