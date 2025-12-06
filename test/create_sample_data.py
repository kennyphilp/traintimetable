#!/usr/bin/env python3

from TiplocParser import TiplocParser
import json

# Parse the full file
parser = TiplocParser()
parsed = parser.parse_file("toc-full.json")

# Extract subsets
tiplocs = parsed.get("TiplocV1", [])[:1000]
schedules = parsed.get("JsonScheduleV1", [])[:1000]

# Write to new files
with open("toc-sample-tiploc.json", "w") as f:
    for item in tiplocs:
        f.write(json.dumps({"TiplocV1": json.loads(item.model_dump_json())}) + "\n")

with open("toc-sample-schedule.json", "w") as f:
    for item in schedules:
        f.write(json.dumps({"JsonScheduleV1": json.loads(item.model_dump_json())}) + "\n")

print("Created toc-sample-tiploc.json and toc-sample-schedule.json")