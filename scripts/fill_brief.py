#!/usr/bin/env python3
"""Fill the test Instance placeholders of a brief from secrets, on the runner only.

The brief in the repo keeps placeholders such as {{TEST_INSTANCE_URL}}: the repo
and its logs are public. This step writes the values of the TEST_* secrets into
the runner's copy of the brief just before the agent reads it. It never prints a
value, and the file is never committed or uploaded (only the encrypted results are).

Usage: python3 scripts/fill_brief.py <brief file>
"""
import os
import re
import sys

NAMES = (
    "TEST_INSTANCE_TYPE",
    "TEST_INSTANCE_URL",
    "TEST_USERNAME",
    "TEST_PASSWORD",
    "TEST_API_TOKEN",
)
NOT_SET = "(not set for this run: skip the steps that need it and say so in the report)"


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: fill_brief.py <brief file>", file=sys.stderr)
        return 2
    path = sys.argv[1]
    with open(path, encoding="utf-8") as f:
        text = f.read()

    filled, missing = [], []
    for name in NAMES:
        token = "{{" + name + "}}"
        if token not in text:
            continue
        value = os.environ.get(name, "").strip()
        if value:
            filled.append(name)
            text = text.replace(token, value)
        else:
            missing.append(name)
            text = text.replace(token, NOT_SET)

    unknown = sorted(set(re.findall(r"\{\{(TEST_[A-Z0-9_]+)\}\}", text)))
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)

    # Names only, never values.
    print(f"{path}: filled {', '.join(filled) or 'nothing'}")
    if missing:
        print(f"::warning::{path}: no secret for {', '.join(missing)}")
    if unknown:
        print(f"::warning::{path}: unknown placeholders {', '.join(unknown)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
