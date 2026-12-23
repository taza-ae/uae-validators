#!/usr/bin/env python3
"""Reads the lines of tools/crosscheck.mjs and checks that Python gives the same answers.

    node tools/crosscheck.mjs | python3 tools/crosscheck.py
"""

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "python" / "src"))

import uae_validators as uv  # noqa: E402


def main():
    seen = 0
    bad = 0
    valid = 0
    for line in sys.stdin.buffer.read().decode("utf-8").split("\n"):
        if not line:
            continue
        case = json.loads(line)
        seen += 1
        got = getattr(uv, case["fn"])(*case["args"])
        if got.get("valid"):
            valid += 1
        if got != case["out"]:
            bad += 1
            if bad <= 20:
                print("DIFFERENT", case["fn"], json.dumps(case["args"]), "\n  js:", case["out"], "\n  py:", got)
    print("%d inputs, %d valid, %d different answers" % (seen, valid, bad))
    return 1 if bad or not seen else 0


if __name__ == "__main__":
    sys.exit(main())
