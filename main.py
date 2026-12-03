#!/usr/bin/env python3
"""Deliver the warning label to make.fun's output folder.

This program takes the one-line warning label stored in entry.txt next to
this file and places an exact copy of it at
$MAKEFUN_OUTPUT_DIR/entry.txt, where the harness picks it up.

It refuses to run when the label file is missing, larger than one mebibyte,
or not decodable as plain UTF-8 text, and it checks the finished copy
byte for byte before exiting successfully.
"""

import os
import sys
from pathlib import Path

MAX_BYTES = 1024 * 1024
LABEL_FILE = "entry.txt"
OUTPUT_FILE = "entry.txt"


def die(message):
    print(f"error: {message}", file=sys.stderr)
    sys.exit(1)


def here():
    return Path(__file__).resolve().parent


def read_label():
    source = here() / LABEL_FILE
    if not source.is_file():
        die(f"{LABEL_FILE} not found beside main.py")
    raw = source.read_bytes()
    if len(raw) > MAX_BYTES:
        die(f"{LABEL_FILE} is {len(raw)} bytes, over the 1 MiB limit")
    try:
        raw.decode("utf-8")
    except UnicodeDecodeError:
        die(f"{LABEL_FILE} is not valid UTF-8 plain text")
    return raw


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")
    destination = Path(out_dir) / OUTPUT_FILE
    destination.parent.mkdir(parents=True, exist_ok=True)
    payload = read_label()
    destination.write_bytes(payload)
    try:
        destination.chmod(0o644)
    except OSError:
        pass
    if destination.read_bytes() != payload:
        die("copy check failed: output differs from entry.txt")
    print(f"wrote {destination} ({len(payload)} bytes)")


if __name__ == "__main__":
    main()
