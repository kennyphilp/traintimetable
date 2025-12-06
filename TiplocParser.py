#!/usr/bin/env python3
"""
Parse `toc-sample` (or another file) and print each `TiplocV1` object found.

Usage:
  python3 testcode/parse_tiploc.py [path/to/file]

If no path is given the script reads `toc-sample` in the current working directory.
"""

import json
import re
import sys
import os
from typing import Any, List, Optional

from models.TipLocV1 import TiplocV1
from models.JsonScheduleV1 import JsonScheduleV1
from models.JsonAssociationV1 import JsonAssociationV1
from models.JsonTimetableV1 import JsonTimetableV1

from pydantic import ValidationError


JSON_OBJ_RE = re.compile(r"\{.*?\}")


class TiplocParser:
    """Parser for line-delimited JSON containing TiplocV1 and related objects.

    Methods:
        - `parse_file(path)`: read a file and return a list of parsed models
        - `parse_content(str)`: parse the full content string and return models
    """

    def __init__(self) -> None:
        self.json_obj_re = JSON_OBJ_RE

    @staticmethod
    def extract_json_substring(s: str) -> Optional[str]:
        """Return a substring that looks like a JSON object `{...}` or None."""
        m = JSON_OBJ_RE.search(s)
        if m:
            return m.group(0)
        return None

    def parse_content(self, content: str) -> List[Any]:
        """Parse the provided text (many lines) and return a list of models.

        Each line may contain a JSON object with a single top-level key:
        `TiplocV1`, `JsonScheduleV1`, `JsonAssociationV1`, or `JsonTimetableV1`.
        ValidationError objects are appended in-place for failing records.
        """
        tiplocv1List: List[TiplocV1] = []
        jsonScheduleV1List: List[JsonScheduleV1] = []
        jsonAssociationV1List: List[JsonAssociationV1] = []
        jsonTimetableV1List: List[JsonTimetableV1] = []
        errors: List[Any] = []
        count = 0

        for lineno, raw in enumerate(content.splitlines(), start=1):
            count += 1
            line = raw.strip()
            if not line:
                continue

            # Try to detect the top-level key quickly to avoid parsing unrelated lines
            try:
                if "TiplocV1" in line:
                    payload = json.loads(line)
                    data = payload["TiplocV1"]
                    model = TiplocV1(**data)
                    tiplocv1List.append(model)
                elif "JsonScheduleV1" in line:
                    payload = json.loads(line)
                    data = payload["JsonScheduleV1"]
                    model = JsonScheduleV1(**data)
                    jsonScheduleV1List.append(model)
                elif "JsonAssociationV1" in line:
                    payload = json.loads(line)
                    data = payload["JsonAssociationV1"]
                    model = JsonAssociationV1(**data)
                    jsonAssociationV1List.append(model)
                elif "JsonTimetableV1" in line:
                    payload = json.loads(line)
                    data = payload["JsonTimetableV1"]
                    model = JsonTimetableV1(**data)
                    jsonTimetableV1List.append(model)
                else:
                    print(f"No recognizable JSON object found at line {lineno}:{line}.")
            except ValidationError as ve:
                print(ve)
                errors.append(ve)
            except json.JSONDecodeError:
                # Attempt to extract a JSON substring and retry once
                sub = self.extract_json_substring(line)
                if sub:
                    try:
                        payload = json.loads(sub)
                        # naive dispatch based on available top-level key
                        if "TiplocV1" in payload:
                            tiplocv1List.append(TiplocV1(**payload["TiplocV1"]))
                        elif "JsonScheduleV1" in payload:
                            jsonScheduleV1List.append(JsonScheduleV1(**payload["JsonScheduleV1"]))
                        elif "JsonAssociationV1" in payload:
                            jsonAssociationV1List.append(JsonAssociationV1(**payload["JsonAssociationV1"]))
                        elif "JsonTimetableV1" in payload:
                            jsonTimetableV1List.append(JsonTimetableV1(**payload["JsonTimetableV1"]))
                        else:
                            print(f"Unrecognised payload at line {lineno}: {line}")
                    except Exception as exc:
                        errors.append(exc)
                else:
                    print(f"Failed to parse JSON at line {lineno}: {line}")

        print(f"Processed {count} lines.")
        return {
            "TiplocV1": tiplocv1List,
            "JsonScheduleV1": jsonScheduleV1List,
            "JsonAssociationV1": jsonAssociationV1List,
            "JsonTimetableV1": jsonTimetableV1List,
            "errors": errors,
        }

    def parse_file(self, path: str) -> List[Any]:
        """Read `path` and parse its content into models."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

        with open(path, "r", encoding="utf-8") as fh:
            content = fh.read()

        return self.parse_content(content)


def main(argv: list[str]) -> int:
    #path = argv[1] if len(argv) > 1 else "toc-sample.json"
    path = argv[1] if len(argv) > 1 else "toc-full.json"

    parser = TiplocParser()
    try:
        results = parser.parse_file(path)
    except FileNotFoundError as exc:
        print(exc)
        return 1

    for item in results:
        print(f"Parsed: {item}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
