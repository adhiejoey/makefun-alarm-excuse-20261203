"""Alarm clock excuse: read the line, gate it, ship it.

The entry text is kept in entry.txt beside this script. The gate
for this bounty is: UTF-8, exactly one line, 1-100 characters, and
no leading or trailing whitespace. When the line passes, it is
copied byte for byte to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output).

Every check is a small rule in RULES; each rule names the problem
it looks for, so a failure tells you exactly what went wrong.
Standard library only.
"""

import os
import sys
from pathlib import Path

MAX_LEN = 100


def _blank(text):
    return not text.strip()


def _too_long(text):
    return len(text) > MAX_LEN


def _has_edge_space(text):
    return text != text.strip()


def _has_break(text):
    return "\n" in text or "\r" in text


def _has_control(text):
    return any(ord(ch) < 0x20 and ch not in ("\t",) for ch in text)


# Each rule: (short name, predicate, message shown on failure).
RULES = [
    ("blank", _blank, "entry is empty or only whitespace"),
    (
        "too-long",
        _too_long,
        f"entry is longer than {MAX_LEN} characters",
    ),
    (
        "edge-space",
        _has_edge_space,
        "entry has leading or trailing whitespace",
    ),
    ("line-break", _has_break, "entry must be a single line"),
    (
        "control-char",
        _has_control,
        "entry contains a control character",
    ),
]


def read_entry():
    """Return (raw bytes, decoded text) for entry.txt, or fail."""
    path = Path(__file__).resolve().parent / "entry.txt"
    try:
        raw = path.read_bytes()
    except OSError as exc:
        print(f"error: cannot read {path}: {exc}", file=sys.stderr)
        return None, None
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"error: entry.txt is not valid UTF-8: {exc}", file=sys.stderr)
        return None, None
    return raw, text


def problems_for(text):
    """Collect the names of every rule the text breaks."""
    found = []
    for name, predicate, _message in RULES:
        if predicate(text):
            found.append(name)
    return found


def describe(problems):
    lookup = {name: message for name, _pred, message in RULES}
    return "; ".join(lookup[name] for name in problems)


def write_output(raw):
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    folder = Path(out_dir)
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / "entry.txt"
    try:
        dest.write_bytes(raw)
    except OSError as exc:
        print(f"error: cannot write {dest}: {exc}", file=sys.stderr)
        return None
    if dest.read_bytes() != raw:
        print("error: output does not match entry.txt", file=sys.stderr)
        return None
    return dest


def main():
    raw, text = read_entry()
    if raw is None:
        return 1
    problems = problems_for(text)
    if problems:
        print(f"error: {describe(problems)}", file=sys.stderr)
        return 1
    dest = write_output(raw)
    if dest is None:
        return 1
    print(f"wrote {len(text)}-character entry to {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
