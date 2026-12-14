#!/usr/bin/env python3
"""Stage reviewed APEX browser evidence separately from the V2 release."""
import argparse
from datetime import datetime
from hashlib import sha256
import json
from pathlib import Path
import re
import shutil
from zoneinfo import ZoneInfo

app = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("run")
args = parser.parse_args()
if not re.fullmatch(r"[0-9a-f]{12}", args.run):
    raise SystemExit("Specify a valid Playwright test run ID.")

test_results = app / "test-results"
source = test_results / "db-browser-captures" / args.run
destination = app.parent / "docs/application/evidence/apex"
report = json.loads((test_results / "db-browser.json").read_text())
stats = report["stats"]
if stats["expected"] != 14 or stats["unexpected"] or stats["skipped"]:
    raise SystemExit("Stage evidence after all fourteen live journeys pass.")

def read_journeys(suite):
    for spec in suite["specs"]:
        for item in spec["tests"]:
            outcome = item["results"][-1]
            yield {"journey": spec["title"], "status": outcome["status"], "durationMs": outcome["duration"]}
    for section in suite.get("suites", []):
        yield from read_journeys(section)

def ist(timestamp):
    return datetime.fromisoformat(timestamp.replace("Z", "+00:00")).astimezone(ZoneInfo("Asia/Kolkata")).isoformat()

journeys = [item for suite in report["suites"] for item in read_journeys(suite)]
assert len(journeys) == 14 and all(item["status"] == "passed" for item in journeys)
begin = ist(stats["startTime"])
screens = sorted(source.glob("*.png"))
if len(screens) < 27:
    raise SystemExit(f"Run is missing application screen evidence. Found {len(screens)} PNG files.")
manifest = []
for image in screens:
    record = json.loads(image.with_suffix(".json").read_text())
    if record["filename"] != image.name or record["sha256"] != sha256(image.read_bytes()).hexdigest():
        raise SystemExit(f"Invalid capture: {image.name}")
    record["timestamp"] = ist(record["timestamp"])
    if record["timestamp"] < begin:
        raise SystemExit("Capture must belong to the reported run.")
    record["chapter"] = "7 · Application results and snapshots"
    record["source"] = "Production Next.js and Chromium against the isolated application test target"
    manifest.append(record)

(dest := destination / "screens").mkdir(parents=True, exist_ok=True)
for image in screens:
    shutil.copy2(image, dest / image.name)
(dest / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
(destination / "browser-results.json").write_text(json.dumps({
    "run": args.run, "startedAt": begin, "scope": "voltledger_v2_app_test",
    "stats": stats, "journeys": journeys,
}, indent=2) + "\n")
for name in ("performance.json", "apex-accessibility.json"):
    shutil.copy2(source / name, destination / name)
print(f"Staged {len(manifest)} reviewed APEX browser captures and the passing test summary.")
