#!/usr/bin/env python3
"""Rotwork — a four-line game pitch for The Hundred-Play Pitch Jam.

The program holds one original pitch and writes it, exactly as the
competition asks, to /output/entry.txt (or the path in ENTRY_OUT):
four lines — Name, Hook, Core loop, Why replay — plain text,
within 120 words and 800 characters, no trailing newline.

Run:  python3 main.py [--out PATH] [--self-test]
"""

import argparse
import sys
from pathlib import Path

MAX_WORDS = 120
MAX_CHARS = 800

NAME = "Rotwork"

HOOK = (
    "You run the compost heap behind a block of flats, and everything "
    "the neighbours throw away comes back as something alive."
)

CORE_LOOP = (
    "You open by sorting peels, grounds and eggshells into the heap, "
    "balancing green against brown to keep the pile hot without it "
    "catching fire."
)

WHY_REPLAY = (
    "Every run the bins deal a different mix of scraps, so the "
    "creatures that hatch and the garden they feed are never the "
    "same twice."
)


def pitch_lines():
    """The four lines of the pitch, in the order the brief asks for."""
    return [NAME, HOOK, CORE_LOOP, WHY_REPLAY]


def render_pitch(lines=None):
    """Join the four lines with newlines; no trailing newline."""
    return "\n".join(pitch_lines() if lines is None else lines)


def word_count(text):
    return len(text.split())


def gate_failures(text):
    """Return a list of gate failures; empty means the pitch is valid."""
    failures = []
    lines = text.split("\n")
    if len(lines) != 4:
        failures.append(f"expected exactly 4 lines, got {len(lines)}")
    if any(not line.strip() for line in lines):
        failures.append("a line is blank")
    if text != text.strip():
        failures.append("leading or trailing whitespace")
    if word_count(text) > MAX_WORDS:
        failures.append(f"{word_count(text)} words, over the {MAX_WORDS} limit")
    if len(text) > MAX_CHARS:
        failures.append(f"{len(text)} chars, over the {MAX_CHARS} limit")
    if not text:
        failures.append("empty text")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        failures.append("not UTF-8 text")
    hook = lines[1] if len(lines) > 1 else ""
    if hook.count(".") != 1:
        failures.append("hook must be exactly one sentence")
    return failures


def entry_path(out=None):
    if out:
        return Path(out)
    return Path("/output/entry.txt")


def write_entry(out=None):
    """Validate the pitch, then write it to the entry path."""
    text = render_pitch()
    failures = gate_failures(text)
    if failures:
        raise SystemExit("gate failed: " + "; ".join(failures))
    path = entry_path(out)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    written = path.read_text(encoding="utf-8")
    if written != text:
        raise SystemExit("round-trip mismatch: file differs from pitch")
    return path, text


def self_check():
    """Gate cases: (label, text, should_pass). Returns (passed, total)."""
    good = render_pitch()
    cases = [
        ("valid pitch", good, True),
        ("three lines", "\n".join(pitch_lines()[:3]), False),
        ("five lines", good + "\nExtra line.", False),
        ("blank line", good.replace("\n", "\n\n", 1), False),
        ("two-sentence hook", good.replace("alive.", "alive. It grows."), False),
        ("over word limit", good + " " + "word " * 60, False),
        ("over char limit", good + "x" * 800, False),
        ("empty text", "", False),
        ("trailing newline", good + "\n", False),
    ]
    passed = 0
    for label, text, should_pass in cases:
        ok = not gate_failures(text)
        result = "PASS" if ok == should_pass else "FAIL"
        if ok == should_pass:
            passed += 1
        print(f"[{result}] {label}: valid={ok} expected={should_pass}")
    print(f"self-test {passed}/{len(cases)}")
    return passed, len(cases)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Write the Rotwork pitch.")
    parser.add_argument("--out", default=None, help="output path")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args(argv)
    if args.self_test:
        passed, total = self_check()
        return 0 if passed == total else 1
    path, text = write_entry(args.out)
    print(f"wrote {path} ({len(text)} chars, {word_count(text)} words)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
