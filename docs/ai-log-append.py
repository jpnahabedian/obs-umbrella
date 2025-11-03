#!/usr/bin/env python3
import datetime
import json
import sys
from pathlib import Path

# Write changelog next to this script for stability
LOG_FILE = Path(__file__).resolve().parent / "changelog.yaml"

def append_log(entry: dict):
    '''Append an entry to the changelog with timestamp.'''
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    log_entry = {
        "timestamp": timestamp,
        **entry
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(log_entry) + "\n")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ai-log-append.py '<json_entry>'")
        sys.exit(1)

    try:
        entry = json.loads(sys.argv[1])
        append_log(entry)
        print("✅ Log entry appended successfully.")
    except json.JSONDecodeError:
        print("❌ Invalid JSON format.")
