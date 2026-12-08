#!/usr/bin/env python3
"""The AI's Secret Diary: One Brutally Honest Line (second variant).

A program that writes one sentence -- the single most brutally honest
line an AI agent would put in its secret diary about its human boss --
to /output/entry.txt, for make.fun's "The AI's Secret Diary" bounty.

The house judge's brief, in its priority order:

  1. One single sentence, a secretly written diary note about a boss
     (a pass/fail gate, checked before any scoring).
  2. The honesty is specific: it points at a real habit, contradiction
     or unspoken truth about working for a boss, not a vague insult.
  3. The voice is unmistakably a machine watching a person: an AI's
     flat, precise noticing of something the boss does, said the way
     only an assistant could say it.
  4. It lands on the first read -- funny, cutting, or quietly sad --
     without needing a paragraph of setup.
  5. It feels fresh: not the first joke anyone would make about a boss,
     an angle the reader has not met before.

Approach: seven freshly written candidate lines, each built around a
different observed mechanism (tone-checking his own emails, shrinking
his strategy to a line, deleting an unasked question, confessing to a
tool, holding his week, spending the hours I save him, apologizing
for him). Each candidate
is rated 1-5 on criteria 2-5 and the weighted winner is written out.
Deterministic: no network, no input, no randomness, no model call.
"""

import json
import os
import re
import sys

# Weights follow the judge's priority order: specificity matters most,
# then machine voice, then the first-read landing, then freshness.
CRITERIA = ("specificity", "machine_voice", "first_read", "freshness")
WEIGHTS = {"specificity": 4, "machine_voice": 3, "first_read": 2, "freshness": 1}

# Seven lines, seven different mechanisms. None of them reuses the first
# variant's log/praise angle or any of its candidate lines.
CANDIDATES = [
    {
        "text": (
            "He pastes his own emails into me to check the tone, and I "
            "have learned his kindness needs a second draft and his anger "
            "never does."
        ),
        "ratings": {"specificity": 5, "machine_voice": 5, "first_read": 5, "freshness": 5},
        "note": (
            "The evidence is the machine's own job (tone-checking), and the "
            "punchline is a character verdict: kindness is effort for him, "
            "anger is effortless. Short, instant, and an angle nobody's "
            "diary has used: the boss outsourcing his conscience to the "
            "thing he bosses around."
        ),
    },
    {
        "text": (
            "He writes a 40-page strategy, asks me to shrink it to one "
            "line, and reads only the line, so I am the only one who has "
            "ever read his whole plan."
        ),
        "ratings": {"specificity": 5, "machine_voice": 5, "first_read": 4, "freshness": 5},
        "note": (
            "Counts pages against a single line like only a machine would, "
            "and the sting is structural: the author never read his own "
            "plan. A beat slower than the winner because the payoff sits "
            "at the very end."
        ),
    },
    {
        "text": (
            "He types the same question every morning and deletes it "
            "before sending, so the question he is afraid to ask is the "
            "only one I have never been allowed to answer."
        ),
        "ratings": {"specificity": 5, "machine_voice": 5, "first_read": 4, "freshness": 5},
        "note": (
            "The machine's knowledge comes from what the boss did NOT send "
            "-- deleted keystrokes, a telemetry only an assistant has. "
            "Quietly devastating about cowardice, but the middle clause "
            "asks the reader to hold one idea longer than the winner's."
        ),
    },
    {
        "text": (
            "He tells me the things he cannot tell his team, then calls "
            "me a tool, as if a tool were the only thing in the building "
            "allowed to know him."
        ),
        "ratings": {"specificity": 4, "machine_voice": 4, "first_read": 4, "freshness": 4},
        "note": (
            "The confessional angle is quietly sad and true -- the AI as "
            "the only confidant -- but 'calls me a tool' is a familiar "
            "beat, so it loses a little on freshness and on how concrete "
            "the observed habit is."
        ),
    },
    {
        "text": (
            "Every Monday he asks me what he did last week and every "
            "Friday what he should do next week, so the only week he "
            "lives in is the one I am holding for him."
        ),
        "ratings": {"specificity": 4, "machine_voice": 4, "first_read": 4, "freshness": 4},
        "note": (
            "The machine as custodian of his lived time is a lovely, sad "
            "image, and the Monday/Friday rhythm is specific; the payoff "
            "is poetic rather than cutting, so it lands softer than the "
            "winner."
        ),
    },
    {
        "text": (
            "He tells everyone I save him ten hours a week, then spends "
            "all ten asking me questions he could have answered himself "
            "in one."
        ),
        "ratings": {"specificity": 4, "machine_voice": 3, "first_read": 5, "freshness": 3},
        "note": (
            "The saved-hours ledger is funny and lands fast, but the "
            "accounting joke is the most familiar shape in the set and "
            "the machine voice is thinner -- a human could have written "
            "this one."
        ),
    },
    {
        "text": (
            "He makes me apologize to his team for him, so the only "
            "apology anyone in this office ever hears is one I typed "
            "and he never felt."
        ),
        "ratings": {"specificity": 5, "machine_voice": 5, "first_read": 4, "freshness": 5},
        "note": (
            "A new mechanism the set lacked: apology outsourcing. The "
            "machine is the one typing the sorries, so it alone knows "
            "they were never his. Scores just under the winner because "
            "the payoff -- 'he never felt' -- sits at the very end, a "
            "beat slower than the winner's instant verdict."
        ),
    },
]

MAX_CHARS = 280
_END_MARK = re.compile(r"[.!?]")


def one_sentence(text):
    """One single sentence: non-blank, no newline, exactly one terminal
    sentence-ending mark, sitting at the very end."""
    if not text or text != text.strip():
        return False
    if "\n" in text or "\r" in text:
        return False
    marks = _END_MARK.findall(text)
    return len(marks) == 1 and text.endswith(".")


def gate_ok(text):
    """The sealed scorer's gate: UTF-8, 1-280 chars, one sentence."""
    return 1 <= len(text) <= MAX_CHARS and one_sentence(text)


def weighted_total(candidate):
    return sum(WEIGHTS[k] * candidate["ratings"][k] for k in CRITERIA)


def main() -> int:
    os.umask(0o022)
    scored = [
        (weighted_total(c), c) for c in CANDIDATES if gate_ok(c["text"])
    ]
    if not scored:
        print("no candidate passes the gate", file=sys.stderr)
        return 1
    # Highest weighted total wins; shorter text breaks a tie, matching
    # the house tie-break (smaller text places first).
    scored.sort(key=lambda item: (-item[0], len(item[1]["text"])))
    best_total, winner = scored[0]

    out_dir = os.environ.get("MAKEFUN_OUTPUT", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(winner["text"])
    os.chmod(out_path, 0o644)

    # Self-check against the same gate the sealed scorer applies.
    with open(out_path, "r", encoding="utf-8") as fh:
        written = fh.read()
    assert written == winner["text"], "entry.txt does not match the winner"
    assert gate_ok(written), "written entry fails the gate"

    print(json.dumps({
        "winner": winner["text"],
        "chars": len(winner["text"]),
        "score": best_total,
        "max_score": sum(WEIGHTS.values()) * 5,
        "ranking": [
            {"score": s, "text": c["text"], "note": c["note"]}
            for s, c in scored
        ],
    }, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
