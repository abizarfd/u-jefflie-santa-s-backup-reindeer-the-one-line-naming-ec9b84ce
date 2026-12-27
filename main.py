#!/usr/bin/env python3
"""Santa's Backup Reindeer: write one naming line to the entry file.

The joke has to do three jobs in one breath: name a specific backup
reindeer nobody else would invent, give him a petty reason for existing,
and land a small twist on the final words. Three candidates are scored
against those jobs; the winner is written out deterministically.
"""

import os
from pathlib import Path

MAX_CHARS = 160
DEFAULT_OUTPUT = "/output/entry.txt"

# Each candidate: (line, name_specificity, petty_reason, final_twist, voice)
# Scores are my editorial judgement, 0-5, recorded so the choice is auditable
# rather than a bare hard-coded string.
CANDIDATES = [
    (
        "Santa's backup: Sir Reginald Foghorn III, hired when HR finally "
        "realised Rudolph's nose was a single point of failure with antlers.",
        5,  # pompous full name plus a numeral nobody else will pick
        5,  # backup exists because of an HR risk assessment, not magic
        5,  # "with antlers" reframes the corporate phrase at the last beat
        5,  # deadpan corporate voice against a fairy-tale subject
    ),
    (
        "Santa's backup is Kevin, on standby since 1847, still clutching a "
        "tiny union card and a grudge against Blitzen.",
        3,  # Kevin is funny-plain but a name others may also reach for
        4,  # centuries on standby is properly petty
        4,  # the grudge lands, though Blitzen is an obvious reference
        4,  # warm and dry
    ),
    (
        "Santa's backup is Spreadsheet, the only reindeer who read the "
        "Christmas Eve rota, brought snacks, and colour-coded the chimneys.",
        4,  # Spreadsheet is concrete and unlikely to be duplicated
        3,  # competence is charming, but less petty than an HR hire
        3,  # colour-coded chimneys is a smile, not a sharp twist
        4,  # cosy office voice
    ),
]

BANNED = ("rudolph's backup", "blitzen jr", "dasher2", "dasher ii", "backup rudolph")


def validate(line: str) -> str:
    """Enforce the gate: one UTF-8 line, 1-160 chars, naming the backup."""
    if not isinstance(line, str):
        raise TypeError("entry must be text")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line")
    if not line.strip():
        raise ValueError("entry must not be only whitespace")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, limit is {MAX_CHARS}")
    line.encode("utf-8")  # raises if not encodable as UTF-8
    lowered = line.lower()
    if "santa" not in lowered or "backup" not in lowered:
        raise ValueError("entry must explicitly name Santa's backup reindeer")
    for banned in BANNED:
        if banned in lowered:
            raise ValueError(f"entry uses an obvious name: {banned}")
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing space")
    return line


def audit(candidate) -> dict:
    """Score one candidate the way the judge brief is ordered.

    Naming the backup is a pass/fail gate in validate(); here wit and
    originality (name + petty reason + twist) outweigh economy, and
    voice breaks what is left. Economy rewards lines that land well
    inside the cap instead of padding up to it.
    """
    line, name, petty, twist, voice = candidate
    validate(line)
    economy = 5 if len(line) <= 120 else 4 if len(line) <= 140 else 3
    total = (name * 3) + (petty * 3) + (twist * 3) + (voice * 2) + economy
    return {
        "line": line,
        "chars": len(line),
        "name": name,
        "petty_reason": petty,
        "final_twist": twist,
        "voice": voice,
        "economy": economy,
        "total": total,
    }


def choose() -> str:
    """Return the highest-scoring validated candidate, deterministically."""
    scored = [audit(candidate) for candidate in CANDIDATES]
    # max() keeps the first entry on a tie, so the result never varies.
    best = max(scored, key=lambda row: row["total"])
    return validate(best["line"])


def main() -> None:
    output = Path(os.environ.get("OUTPUT_PATH") or DEFAULT_OUTPUT)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(choose(), encoding="utf-8")


if __name__ == "__main__":
    main()
