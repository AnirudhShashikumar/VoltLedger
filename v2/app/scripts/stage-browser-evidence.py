#!/usr/bin/env python3
"""Stage reviewed files for an explicit, successfully tested browser run."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from zoneinfo import ZoneInfo

app = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser()
parser.add_argument("run", help="The 12-character ID of the reviewed browser capture run")
args = parser.parse_args()
if not re.fullmatch(r"[0-9a-f]{12}", args.run):
    raise SystemExit("Invalid browser run ID.")

reports = app / "test-results"
source = reports / "db-browser-captures" / args.run
target = app.parent / "docs/application/evidence/final/screens"
results = json.loads((reports / "db-browser.json").read_text())
if results.get("stats", {}).get("expected") != 10 or results["stats"].get("unexpected") != 0:
    raise SystemExit("Stage only after all ten browser journeys pass.")
manifest = []
files = sorted(source.glob("[0-9][0-9]-*.json"))
if len(files) != 22:
    raise SystemExit(f"Expected the 22 scripted screenshots. Found {len(files)}.")
for note in files:
    record = json.loads(note.read_text())
    filename = record["filename"]
    if filename != note.stem + ".png":
        raise SystemExit(f"Capture name mismatch: {note.name}")
    png = source / filename
    if sha256(png.read_bytes()).hexdigest() != record["sha256"]:
        raise SystemExit(f"Invalid capture hash: {filename}")
    recorded_at = datetime.fromisoformat(record["timestamp"].replace("Z", "+00:00"))
    record["timestamp"] = recorded_at.astimezone(ZoneInfo("Asia/Kolkata")).isoformat()
    manifest.append((png, record))
target.mkdir(parents=True, exist_ok=True)
for png, _ in manifest:
    shutil.copy2(png, target / png.name)
(target / "manifest.json").write_text(json.dumps([row for _, row in manifest], indent=2)+"\n")
print(f"Staged {len(manifest)} screenshots.")
