#!/usr/bin/env python3
"""Parse the score fields of a capture-panel gate — the one shared parser.

A gate (`reviews/capture-panel/<model>/dag/<persona>/gate-chNNN.md`) ends its
reaction with a block of labelled lines, then an optional LEDGER:

    DECISION: CONTINUE
    CAPTURE: 9
    NEXT: 9
    HEAT: 2
    ROMANCE: 3
    ALMOST-STOPPED: none
    WHY: ...

`capture_delta.py`, `capture_stats.py`, `almost_stopped_audit.py`,
`capture_dag.py` (STOP detection) and `chronology_html.py` (the gate pill's
decision) all read those fields through `parse_fields()`; do not write another
field regex.

Tolerated label forms: an optional list bullet (`-`, `*`, `+`), optional
markdown emphasis (`**`, `__`, `*`, `_`) before the label and before and/or
after the colon (`**CAPTURE:** 10`, `**CAPTURE**: 10`), and `ALMOST STOPPED`
for `ALMOST-STOPPED`. Labels are upper-case, at line start.

Each value is bounded to its own field: a value may wrap onto following
non-blank lines, and ends at a blank line, the next field label, a markdown
heading, a horizontal rule, or a section header line (`LEDGER`, `NOTES`). In
the gates on file every field is a single line; the one wrapped WHY
(glm-5.3 romance-graduate ch044) carries a trailing `ALMOST-STOPPED note:`
line, which stays with WHY. Nothing runs into the LEDGER block.
"""
from __future__ import annotations

import re

FIELDS = ("DECISION", "CAPTURE", "NEXT", "ENDING", "VOLUME", "HEAT", "ROMANCE", "ALMOST-STOPPED",
          "DRAG", "AGAIN", "PEAK", "WHY")
# DRAG, AGAIN and PEAK (author 2026-12-29): split out of ALMOST-STOPPED, which had been
# carrying exit moments, long stretches and peak lines alike. Absent from earlier gates.
# ENDING and VOLUME are the volume file's scores (gate-chNNN.vol.md, 2026-12-24).
SCORES = ("CAPTURE", "NEXT", "HEAT", "ROMANCE")

_EMPH = r"(?:\*\*|__|\*|_)?"
LABEL_RE = re.compile(
    rf"^[ \t]*(?:[-*+][ \t]+)?{_EMPH}"
    r"(DECISION|CAPTURE|NEXT|ENDING|VOLUME|HEAT|ROMANCE|ALMOST[- ]STOPPED|DRAG|AGAIN|PEAK|WHY)"
    rf"{_EMPH}[ \t]*:{_EMPH}[ \t]*(.*?)[ \t]*$")
# Lines that close a field without being one: headings, rules, section heads.
_BOUNDARY_RE = re.compile(
    r"^\s*(?:#|(?:[-*_][ \t]*){3,}$|\W*(?:LEDGER|NOTES)\W*$)")
_LEAD_EMPH = re.compile(r"^[*_]*\s*")


# A chapter gate is exactly gate-chNNN.md. A volume's last chapter also has a volume
# file beside it, gate-chNNN.vol.md (author ruling 2026-12-24): it sorts right after
# its gate, but it is not a chapter gate and must never be counted as one.
CHAPTER_GATE_RE = re.compile(r"^gate-ch(\d{3})\.md$")
VOLUME_FILE_RE = re.compile(r"^gate-ch(\d{3})\.vol\.md$")


def is_chapter_gate(name: str) -> bool:
    return bool(CHAPTER_GATE_RE.match(name))


def _canon(label: str) -> str:
    return "ALMOST-STOPPED" if label.startswith("ALMOST") else label


def parse_fields(text: str | None) -> dict[str, str]:
    """Field label -> value for the fields present in a gate's text.

    Keys are the canonical labels in FIELDS. Values are stripped; a wrapped
    value's continuation lines are joined with single spaces. The first
    occurrence of a label wins. Absent fields are absent from the dict."""
    out: dict[str, str] = {}
    current: str | None = None
    for line in (text or "").splitlines():
        m = LABEL_RE.match(line)
        if m:
            key = _canon(m.group(1))
            if key in out:            # a repeated label: never overwrite the first
                current = None
                continue
            current = key
            out[key] = m.group(2)
        elif current and line.strip() and not _BOUNDARY_RE.match(line):
            out[current] = f"{out[current]} {line.strip()}".strip()
        else:
            current = None
    return out


def score(value: str | None) -> int | None:
    """The integer a score field opens with (`9`, `**9**`, `9/10` -> 9), else None."""
    if value is None:
        return None
    m = re.match(r"(\d+)", _LEAD_EMPH.sub("", value))
    return int(m.group(1)) if m else None


def decision(fields: dict[str, str]) -> str | None:
    """The DECISION's first word, emphasis stripped (`**STOP**` -> `STOP`), else None."""
    v = fields.get("DECISION")
    if v is None:
        return None
    word = _LEAD_EMPH.sub("", v).split(maxsplit=1)
    return word[0].strip("*_") if word else None


def is_stop(fields: dict[str, str]) -> bool:
    """True when the gate's DECISION is STOP (case-insensitive)."""
    d = decision(fields)
    return bool(d) and d.upper().startswith("STOP")
