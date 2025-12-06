#!/usr/bin/env python3
"""
Small utility to parse a TOC list JSON file and return `TocInfo` models.

Usage:
  python3 parse_tocs.py [path/to/TocList.json]

This module exposes `TocParser` which can be reused from other code.
"""

import json
import re
import sys
import os
from typing import Any, List, Optional

from models.TocInfo import TocInfo

from pydantic import ValidationError


JSON_OBJ_RE = re.compile(r"\{.*?\}")


class TocParser:
    """Parser for TOC list files.

    Example:
        p = TocParser()
        toc_list = p.parse_file('TocList.json')
    """

    def __init__(self) -> None:
        self.json_obj_re = JSON_OBJ_RE

    @staticmethod
    def extract_json_substring(s: str) -> Optional[str]:
        """Return a substring that looks like JSON object { ... } or None."""
        m = JSON_OBJ_RE.search(s)
        if m:
            return m.group(0)
        return None

    def parse_content(self, json_str: str) -> List[TocInfo]:
        """Parse a JSON string containing a top-level `TOCList` array and return models."""
        toc_list: List[TocInfo] = []
        data = json.loads(json_str)
        if not isinstance(data, dict) or "TOCList" not in data:
            raise ValueError("Expected top-level key 'TOCList' containing an array of TOC objects")

        for item in data["TOCList"]:
            try:
                model = TocInfo(**item)
                toc_list.append(model)
            except ValidationError as ve:
                # keep failing records visible by appending the error object
                print(f"Validation error for item: {item}\n{ve}")\
                
        return toc_list

    def parse_file(self, path: str) -> List[TocInfo]:
        """Read `path` and parse it into a list of `TocInfo` models (or ValidationError objects)."""
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")

        with open(path, "r", encoding="utf-8") as fh:
            json_str = fh.read()

        return self.parse_content(json_str)


def main(argv: list[str]) -> int:
    path = argv[1] if len(argv) > 1 else "TocList.json"
    parser = TocParser()
    try:
        toc_list = parser.parse_file(path)
    except FileNotFoundError as exc:
        print(exc)
        return 1
    except Exception as exc:
        print("Error parsing file:", exc)
        return 2

    for item in toc_list:
        print(f"Parsed TocInfo: {item}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
