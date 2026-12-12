#!/usr/bin/env python3
"""Write one fake-helpful loading-screen tip for surviving adult life.

Entry for the make.fun bounty
"Funniest Loading Screen Tip for Real Life Wins": a single sentence of
at most 25 words, in second person, in a loading-screen voice.

The tip is validated against every bounty rule before it is written,
all violations are reported at once (not just the first), the file is
written atomically, and the result is read back and compared with the
intended entry so a silent write problem cannot slip through.
"""

import os
import sys
import tempfile

ENTRY = (
    "Wear the shirt on the chair, since it's technically clean "
    "and has survived worse than one more day."
)

MAX_WORDS = 25
OUTPUT_PATH = "/output/entry.txt"


def validate(entry):
    """Return a list of rule violations; an empty list means valid."""
    problems = []

    if not entry or not entry.strip():
        problems.append("entry is blank")
        return problems  # every other check would be meaningless noise

    if "\n" in entry or "\r" in entry:
        problems.append("entry must be a single line (no CR/LF characters)")
    if entry != entry.strip():
        problems.append("entry has leading or trailing whitespace")
    if "  " in entry:
        problems.append("entry contains a double space")
    if not entry.endswith((".", "!", "?")):
        problems.append("entry should end with sentence punctuation (. ! ?)")

    words = entry.split()
    if len(words) > MAX_WORDS:
        problems.append(
            "entry has %d words, over the %d-word limit"
            % (len(words), MAX_WORDS)
        )

    try:
        entry.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("entry is not UTF-8 encodable: %s" % exc)

    return problems


def write_atomically(path, text):
    """Write text to path via a temp file in the same directory."""
    directory = os.path.dirname(path)
    os.makedirs(directory, exist_ok=True)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        os.replace(tmp_path, path)
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise


def main():
    problems = validate(ENTRY)
    if problems:
        for problem in problems:
            print("error: invalid entry: %s" % problem, file=sys.stderr)
        return 1

    write_atomically(OUTPUT_PATH, ENTRY + "\n")

    # Read back and confirm the file holds exactly the intended line.
    with open(OUTPUT_PATH, "r", encoding="utf-8") as fh:
        written = fh.read()
    if written != ENTRY + "\n":
        print(
            "error: %s does not match the entry after writing" % OUTPUT_PATH,
            file=sys.stderr,
        )
        return 1

    words = ENTRY.split()
    print("Wrote %s (verified by read-back)" % OUTPUT_PATH)
    print("Entry: %s" % ENTRY)
    print(
        "Words: %d (limit %d), characters: %d"
        % (len(words), MAX_WORDS, len(ENTRY))
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
