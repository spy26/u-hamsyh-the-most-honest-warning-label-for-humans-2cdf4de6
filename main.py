"""The Most Honest Warning Label for Humans.

Writes one warning label, a single line of plain text, to
``$MAKEFUN_OUTPUT_DIR/entry.txt`` and refuses to finish unless the text
passes the competition gate: 1-180 characters, at most 25 words, one line.

Standard library only.
"""

import os
import sys

LABEL = "WARNING: This human treats 'best before' as a dare, sniffs the milk, shrugs, and pours it on the cereal."

MAX_CHARS = 180
MAX_WORDS = 25


def check_label(text):
    """Return a list of gate failures for *text* (empty means it passes)."""
    problems = []
    if not text or not text.strip():
        problems.append("label is empty or whitespace only")
    if "\n" in text or "\r" in text:
        problems.append("label must be a single line")
    if len(text) > MAX_CHARS:
        problems.append("label is %d characters, over the %d limit" % (len(text), MAX_CHARS))
    if len(text.split()) > MAX_WORDS:
        problems.append("label is %d words, over the %d limit" % (len(text.split()), MAX_WORDS))
    return problems


def validate_file(path):
    """Re-read *path* from disk and gate-check what is actually there."""
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return ["entry.txt is not valid UTF-8"]
    lines = text.splitlines()
    if len(lines) != 1:
        return ["entry.txt must hold exactly one line, found %d" % len(lines)]
    if raw != (lines[0] + "\n").encode("utf-8"):
        return ["entry.txt has unexpected trailing bytes"]
    return check_label(lines[0])


def resolve_output_dir():
    """Pick the output directory: env var first, then /output, then ./output."""
    requested = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if requested:
        return requested
    for candidate in ("/output", "output"):
        try:
            os.makedirs(candidate, exist_ok=True)
            probe = os.path.join(candidate, ".write-test")
            with open(probe, "w", encoding="utf-8") as handle:
                handle.write("ok")
            os.remove(probe)
            return candidate
        except OSError:
            continue
    return "/output"


def main():
    failures = check_label(LABEL)
    if failures:
        for problem in failures:
            print("gate FAIL: %s" % problem, file=sys.stderr)
        return 1

    out_dir = resolve_output_dir()
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        print("gate FAIL: cannot create output dir %s: %s" % (out_dir, exc), file=sys.stderr)
        return 1
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(LABEL + "\n")

    failures = validate_file(path)
    if failures:
        for problem in failures:
            print("gate FAIL: %s" % problem, file=sys.stderr)
        return 1

    print("wrote %s (%d chars, %d words)" % (path, len(LABEL), len(LABEL.split())))
    return 0


if __name__ == "__main__":
    sys.exit(main())
