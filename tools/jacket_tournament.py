#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex", "google-genai"]
# ///
"""Jacket tournament — diverse drafters write a volume's jacket copy; a cross-vendor
panel ranks the drafts blind; the best go back to their own drafters for revision;
repeat; the author picks from the finalists (author design 2026-12-18).

Rounds
  1. Every drafter writes one candidate per angle, from the volume's raw prose (with
     planned-chapter synopses, if any), its arc section, its summary and the jacket
     rules. Each candidate passes the GATE (below) or gets one repair attempt.
  2. Judges see the candidates anonymized and shuffled, with the brief (not the
     prose: judging is cheap), and return a full ranking plus notes. Ranks are summed
     (Borda); the top --top are promoted.
  3. Each promoted candidate goes back to its own drafter with the panel's notes; the
     revision competes against its own previous version and the other promoted ones,
     so a revision cannot make the field worse. Repeat to --rounds.
  The finalists, the panel's reasons and the ledger are written to the run folder.

GATE (mechanical, before any judge sees a candidate)
  - no run of 6+ words shared with the volume's prose (quoting a line spoils it when
    the reader reaches it: the "title drop" effect); 5-word runs only warn, since
    common phrases ("the best thing in her life") collide by chance;
  - no italicized phrase longer than two words (quotation by typography);
  - no age-coded word (the retail screen: girl, teen, young, little, school, ...);
  - 130-230 words (target 150-200), the series line excluded.

LEDGER  audits/jacket/ledger.json accumulates, per drafter model: candidates entered,
promoted per round, finalists, author picks (record with --pick), and the points each
judge gave it (shows own-vendor bias). Printed after every run.

Lanes: claude-* through the headless subscription lane, gpt-* through codex, anything
with a provider_model in ensemble-config.toml through OpenRouter: PAID, --paid only
with the author's authorization for that run.

  tools/jacket_tournament.py --volume 4 --dry-run          # sizes and lanes, no calls
  tools/jacket_tournament.py --volume 4 --paid
  tools/jacket_tournament.py --pick <run-dir> <candidate-id>  # record the author's choice
  tools/jacket_tournament.py --ledger                      # print the ledger
"""
from __future__ import annotations

import argparse
import json
import os
import random
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import checkpoint_bundle  # noqa: E402
import volume_scenes  # noqa: E402

OUT = REPO / "audits" / "jacket"
LEDGER = OUT / "ledger.json"

DRAFTERS = {"opus": "claude-opus-5-5", "sol": "gpt-5.6-sol", "kimi": "kimi-k3.1-pro",
            "glm": "glm-5.3", "deepseek": "deepseek-v4.1-flash-1214", "muse": "muse-wonder",
            "helium": "gemini-helium"}
JUDGES = {"astra": "gpt-6-astra", "neon": "gemini-4-neon", "ergo": "ergo-1.0",
          "muse": "muse-wonder"}
# Defaults after the 2026-12-18 Vol 2 run: ergo dropped as a judge (it spent its whole
# output cap reasoning in two of three rounds); muse judges, and drafts in glm's place.
DEFAULT_DRAFTERS = ["opus", "sol", "kimi", "muse", "deepseek"]
DEFAULT_JUDGES = ["astra", "neon", "muse"]
VENDOR = {"muse": "meta", "seed": "seed", "claude": "anthropic", "gpt": "openai", "kimi": "moonshot", "glm": "zhipu", "mistral": "mistral", "hy4": "tencent", "minimax": "minimax", "qwen": "alibaba",
          "deepseek": "deepseek", "gemini": "google", "ergo": "amazon"}
ANGLES = [
    "Lead with the want: what Vee wants this volume, and who wants her.",
    "Lead with the dramatic irony: what the reader knows that Vee cannot.",
    "Lead with Randi: the friend across the table, and what she is to Vee now.",
    "Lead with the volume's central question, posed so it pulls without answering.",
    "Lead with the two words: the one Vee wants from Pace, and the one she can't find for Randi.",
    "Lead with Pace: the man who shows love in every way but one.",
    "Lead with the title's double meaning: a place at the table.",
    "Lead with Vee's denial: the reasons she keeps finding. Pressure only, never the answer.",
]
# The jacket rule (meta-blurb.md, "No 'girl,' no girlhood, no childhood", author
# 2026-10-20) gates; the wider title-screen words only warn (accepted jackets use
# "a young mathematician" and "a little longer").
AGE_CODED = re.compile(r"\b(girls?|girlhood|child(hood|ren)?|kids?|teens?|teenage(r|d)?|"
                       r"schoolgirls?|babysit\w*|daddy)\b", re.I)
AGE_SOFT = re.compile(r"\b(young|youth|little|bab(y|ies)|school(yard)?|homework|recess|"
                      r"cheer(leader)?s?)\b", re.I)


def vendor(model: str) -> str:
    for k, v in VENDOR.items():
        if model.startswith(k):
            return v
    return model


def words(s: str) -> list[str]:
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", s.lower().replace("’", "'"))


# ------------------------------------------------------------------- the brief
def volume_text(v: int) -> str:
    """Raw prose of volume v (drafted chapters, plus approved synopses marked PLANNED)."""
    import structural_edit
    syn = structural_edit.load_synopses(v)
    drafted = set(volume_scenes.volume_slugs(v, drafted_only=True))
    out = []
    for s in volume_scenes.volume_slugs(v, drafted_only=False):
        if s in drafted:
            out.append(f"\n\n===== {checkpoint_bundle.display_title(s)} =====\n"
                       + checkpoint_bundle.reader_chapter_text(s))
        elif s in syn:
            t, body = syn[s]
            out.append(f"\n\n===== PLANNED CHAPTER (synopsis, not prose): {t} =====\n{body}")
    return "\n".join(out)


def prose_only(v: int) -> str:
    return "\n".join(checkpoint_bundle.reader_chapter_text(s)
                     for s in volume_scenes.volume_slugs(v, drafted_only=True))


def arc_section(v: int) -> str:
    doc = (REPO / "meta" / "meta-plan-volume-arcs.md").read_text(encoding="utf-8")
    m = re.search(rf"^## Volume {v} .*?(?=^## Volume |\Z)", doc, re.M | re.S)
    return m.group(0) if m else ""


def promise_table(v: int) -> str:
    """The volume's jacket-promise section ("Touchpoints and jacket"): what the jacket may
    promise and must not spend. Drafters get it too (author 2026-12-21: a drafter told the
    question but not the must-not-spend list wrote the answer, and the judges failed it)."""
    m = re.search(r"^### Touchpoints and jacket.*?(?=^### |^## |\Z)", arc_section(v), re.M | re.S)
    if not m:
        return ""
    # Drafters get only what may be promised: the "delivered by" column names the payoffs
    # (the chapters, the outcomes), which a drafter must not be handed.
    out = []
    for line in m.group(0).strip().splitlines():
        cells = [c for c in line.strip().strip("|").split("|")] if line.lstrip().startswith("|") else None
        out.append(f"| {cells[0].strip()} |" if cells else line)
    return "\n".join(out)


def drafter_slots(specs: list[str]) -> list[tuple[str, int, list[int]]]:
    """`opus:3 sol:3 kimi:2@1,5` -> [(opus, 3, []), (sol, 3, []), (kimi, 2, [1, 5])]. A bare
    name counts 0 (it takes --angles); `@` pins that model's angles by number (1-based)."""
    out = []
    for sp in specs:
        sp, _, pins = sp.partition("@")
        k, _, n = sp.partition(":")
        if k not in DRAFTERS:
            raise SystemExit(f"unknown drafter {k!r}; choose from {', '.join(DRAFTERS)}")
        out.append((k, int(n) if n else 0, [int(x) for x in pins.split(",") if x]))
    return out


def arc_for_drafters(v: int) -> str:
    """Only the main plot (A) and the plan strand (C), questions and spines, with the
    climax, outcome and coda lines removed (author 2026-12-18): drafters find the
    subplots in the text; judges get the whole arc section to check every promise."""
    sec = arc_section(v)
    keep = []
    for m in re.finditer(r"^### (Main plot|Plan strand|Second strand).*?(?=^### |\Z)", sec,
                         re.M | re.S):
        lines = [l for l in m.group(0).splitlines()
                 if not re.match(r"\s*- \*\*(Climax|Outcome|Coda|Where A and C meet)", l)]
        keep.append("\n".join(lines).strip())
    # The spines quote the book's signature lines; drafters must not be primed to
    # reuse them (the quoting rule), so quotations become an ellipsis.
    lines = []
    for l in "\n\n".join(keep).splitlines():
        q = re.match(r"^\*([^*].*?)\*(.*)$", l)   # the volume's question, italic, kept
        if q:   # the question only; any answer after it is the judges' to know
            lines.append(q.group(1) if q.group(1).rstrip().endswith("?") else q.group(1))
            continue
        l = re.sub(r'"[^"\n]{3,}?"|“[^”\n]{3,}?”', "…", l)
        lines.append(re.sub(r"(?<![*\w])\*(?!\*)[^*\n]{3,}?\*(?!\*)", "…", l))
    return "\n".join(lines)


def summary(v: int) -> str:
    import tomllib
    vols = tomllib.loads((REPO / "meta" / "meta-volumes.toml").read_text())["volume"]
    for x in vols:
        if x.get("ordinal") == v:
            return f"Title: {x['title']}\nSummary: {x['summary']}"
    return ""


def section(doc: str, heading: str) -> str:
    m = re.search(rf"^## {re.escape(heading)}.*?(?=^## |\Z)", doc, re.M | re.S)
    return m.group(0).strip() if m else ""


def rules() -> str:
    """The jacket rules from meta-blurb.md: its header, the design goals (who to attract,
    who to warn off), genre & positioning, and the craft discipline."""
    blurb = (REPO / "meta" / "meta-blurb.md").read_text(encoding="utf-8")
    head = blurb.split("\n## ", 1)[0]
    parts = [head] + [section(blurb, h) for h in
                      ("Blurb design goals", "Genre & positioning", "Craft discipline")]
    return "\n\n".join(p for p in parts if p) + """

Tournament rules (author 2026-12-18):
- Never quote the book, and never closely paraphrase a signature line: a reader who
  meets the line later should meet it fresh. No italicized quotations.
- No age-coded words (girl, girlhood, childhood): retailer filters read them as
  signals of minors. Vee is a woman, a college junior.
- Retail length: 150-200 words before the series line (hard limits 130-230). The
  first two sentences sit above the store's "read more" fold: the hook lives there.
- Promise only what the volume delivers (see the arc section's promise table).
- Turns are hinted, never revealed (author 2026-12-18): state the premise and setup as
  fact (the plan is the hook); show later turns only as pressure ("wants her more than
  she meant to," "it turned real," "getting out of control," "it has begun to cost
  them"); never name what a turn is.
- Legibility (author 2026-12-18): a jacket reader may not have read the earlier volumes.
  Tag each principal briefly at first mention — who they are, and what they are to Vee:
  Vee (a college junior), Pace (a young mathematician), Randi (her glamorous best
  friend). A bare name is not enough.
- End with the series line used by the previous volume's jacket.
"""


# Retail description length for this kind of book (author 2026-12-18: too long or too
# short both hurt): body only, series line excluded. The first two sentences sit above
# the store's "read more" fold and must carry the hook.
LEN_TARGET = (150, 200)
LEN_MIN, LEN_MAX = 130, 230

PERSONAS = REPO / "reviews" / "capture-panel" / "personas"
READERS = [("poly-romance", "TARGET (the shelf, author 2026-12-24: Polyamory Romance): must want to buy, and must trust the deception will cost the people who planned it"),
           ("rom-grad-bicurious", "TARGET: must want to buy"),
           ("fsog-refugee", "TARGET: must want to buy"),
           ("dark-romance", "WARN OFF: must see this is not their book"),
           ("sapphic-reader", "SECONDARY TARGET: should want to buy, knowing the romance is Vee and Pace and the women's thread builds slowly; must not be promised more between the women than this volume delivers")]


def readers() -> str:
    out = ["===== THE READERS THE JACKET IS FOR, AND AGAINST ====="]
    for slug, role in READERS:
        f = PERSONAS / f"{slug}.md"
        if f.exists():
            out.append(f"--- {slug} ({role}) ---\n{f.read_text(encoding='utf-8').strip()}")
    out.append("The f/f-averse reader must also be warned: the sapphic attraction and "
               "kissing are signalled honestly.")
    return "\n\n".join(out)


def prior_jacket(v: int) -> str:
    """The previous volume's accepted jacket, for series voice."""
    return jacket(v - 1)


def jacket(v: int) -> str:
    """The accepted jacket for volume v from meta-blurb.md (first quoted block under a
    `## ` heading naming "Volume v" and "blurb"), without the quote marks."""
    blurb = (REPO / "meta" / "meta-blurb.md").read_text(encoding="utf-8")
    m = re.search(rf"^## [^\n]*blurb[^\n]*Volume {v}\b[^\n]*\n|^## Volume {v} blurb[^\n]*\n",
                  blurb, re.M)
    if not m:
        return ""
    q = re.search(r"((?:^>.*\n?)+)", blurb[m.end():], re.M)
    return "\n".join(l[2:] if l.startswith("> ") else l[1:]
                     for l in q.group(1).splitlines()) if q else ""


# ------------------------------------------------------------------- the gate
def gate(text: str, page: list[str]) -> list[str]:
    errs = []
    body = re.split(r"\*Book \w+ of\*", text)[0]
    w = words(body)
    if not LEN_MIN <= len(w) <= LEN_MAX:
        errs.append(f"length {len(w)} words (target {LEN_TARGET[0]}-{LEN_TARGET[1]}; "
                    f"hard bounds {LEN_MIN}-{LEN_MAX})")
    hits = shared(w, page, 6)
    if hits:
        errs.append("shares 6-word runs with the prose (quoting): " + "; ".join(hits[:6]))
    titles = {t.lower() for t in volume_titles()} | {"with a long spoon"}
    ital = [m for m in re.findall(r"\*([^*\n]+)\*", body)
            if len(m.split()) > 2 and m.strip(" .,").lower() not in titles]
    if ital:
        errs.append("italicized quotation: " + "; ".join(ital[:4]))
    age = sorted({m.group(0).lower() for m in AGE_CODED.finditer(body)})
    if age:
        errs.append("age-coded words: " + ", ".join(age))
    return errs


def shared(w: list[str], page: list[str], n: int) -> list[str]:
    grams = {" ".join(page[i:i + n]) for i in range(len(page) - n + 1)}
    return sorted({" ".join(w[i:i + n]) for i in range(len(w) - n + 1)} & grams)


def warnings(text: str, page: list[str]) -> list[str]:
    out = []
    near = shared(words(re.split(r"\*Book \w+ of\*", text)[0]), page, 5)
    if near:
        out.append("5-word runs shared with the prose (common phrase, or near-quote?): "
                   + "; ".join(near[:6]))
    soft = sorted({m.group(0).lower() for m in AGE_SOFT.finditer(text)})
    if soft:
        out.append(f"retail-screen words to weigh: {', '.join(soft)}")
    return out


def volume_titles() -> list[str]:
    import tomllib
    return [x["title"] for x in
            tomllib.loads((REPO / "meta" / "meta-volumes.toml").read_text())["volume"]]


# ------------------------------------------------------------------- model calls
def call(model: str, system: str, user: str, label: str, paid: bool,
         policy: str = "jacket") -> str:
    if model.startswith("claude-"):
        import authorship_audit
        return authorship_audit.run_claude(model, system, user, label)
    import cold_read
    if model.startswith("gpt-"):
        fn, close = cold_read.make_codex_agent_fn(system_prompt=system, effort="medium")
        try:
            return fn(prompt=user, model=model, label=label).get("output") or ""
        finally:
            close()
    import cold_read_config
    route = str(cold_read_config.load_config()["capture"].get("gemini_route", "openrouter"))
    if model.startswith("gemini") and route == "google":
        # Gemini runs on the direct Google API, never OpenRouter (author 2026-12-21).
        # Paid all the same; needs GEMINI_API_KEY (launch with `bash -ic`).
        if not paid:
            raise SystemExit(f"{model} is a paid Gemini lane; pass --paid only with the "
                             "author's authorization for this run")
        lane = json.loads((REPO / "audits" / "prices" / "baseline.json").read_text())["lanes"]
        pr = lane.get(model)
        fn = cold_read.make_google_agent_fn(system_prompt=system, policy=policy,
                                            prices=(pr["in"], pr["out"]) if pr else None)
        return (fn(prompt=user, model=model, label=label) or {}).get("output") or ""
    provider = cold_read_config.openrouter_models().get(model)
    if not provider:
        raise SystemExit(f"{model} has no provider_model in ensemble-config.toml")
    if not paid:
        raise SystemExit(f"{model} is a paid OpenRouter lane; pass --paid only with the "
                         "author's authorization for this run")
    fn = cold_read.make_openrouter_agent_fn(system_prompt=system, policy=policy,
                                            api_key=os.environ["OPENROUTER_API_KEY"])
    return fn(prompt=user, model=provider, label=label).get("output") or ""


def clean(raw: str) -> str:
    m = re.search(r"<jacket>(.*?)</jacket>", raw, re.S)
    t = (m.group(1) if m else raw).strip()
    # Drop the series/tagline line if a drafter copies it in: it is fixed copy, not the
    # jacket body, and in italics it tripped the quotation and length gates (2026-12-24).
    lines = t.split("\n")
    while lines and re.match(r"^[*_]*Book \w+ of\b", lines[-1].strip()):
        lines.pop()
        while lines and not lines[-1].strip():
            lines.pop()
    return "\n".join(lines).strip()


DRAFT_SYS = ("You write jacket copy for a literary erotica series. You have read the "
             "volume in full. Write one jacket for it. Return only the jacket text inside "
             "<jacket>...</jacket>.")
JUDGE_SYS = ("You judge jacket copy for a literary erotica series, blind. Rank every "
             "candidate. Be exacting about craft, honesty to the book, and pull; reward "
             "copy that sells the volume without spending its best lines. Return JSON only.")
RUBRIC = """Judge each candidate on:
1. Reader fit: would the two TARGET readers buy on it? Would the dark-romance reader
   see it is not their book? Would the sapphic reader buy it (secondary target) while
   expecting no more between the women than this volume delivers, with Pace plainly the
   centre? Is the f/f-averse reader warned? Honesty here comes from not over-promising,
   never from announcing a limit: a stated ceiling ("only kisses") gives away a reveal and
   counts against the copy (author 2026-12-21).
2. Honesty: every promise is delivered by this volume (see the brief); nothing past it
   is spent; the plan is foregrounded; no threesome promised before the last book.
3. Fresh lines: no quoting or near-quoting of the book's own signature lines.
4. Voice: explicit, warmth-first, never coy; reads as prose, not a list.
5. Series fit with the previous volume's jacket.
6. Legibility: could a reader who never read the earlier volumes tell who Vee, Pace and
   Randi are, and what each is to Vee, from their first mention?
Turns are hinted, never revealed: a candidate that names anything on the volume's
"Do not spend" list (in the arc section) makes an UNKEPT promise. Pressure-language that
only hints is fine. Anything under "Safe to promise" is delivered.
Before ranking, list every promise each candidate makes (an event, a turn, a feeling,
a relationship state) and check it against the volume's arc. A promise the volume does
not deliver, or one spent from a later volume, is UNKEPT.
Return JSON: {"ranking": ["C3", "C1", ...all ids, best first],
 "notes": {"C3": {"strength": "...", "weakness": "...", "revise": "one concrete instruction",
                  "unkept": ["each unkept promise, quoted from the candidate"]}, ...},
 "lines": [{"id": "C5", "line": "a sentence copied exactly from that candidate"}]}
"lines": up to two of the best single sentences from candidates OUTSIDE your top three,
copied exactly, worth offering to the other writers."""


def draft(model, angle, brief, prose, v, paid, label):
    user = (f"{brief}\n\nANGLE: {angle}\n\n===== THE VOLUME =====\n{prose}\n\n"
            f"Write the jacket for Book {v}.")
    return clean(call(model, DRAFT_SYS, user, label, paid))


def repair(model, text, errs, brief, paid, label):
    user = (f"{brief}\n\nYour jacket failed a mechanical check:\n- " + "\n- ".join(errs) +
            f"\n\nRevise it to pass, changing as little else as you can.\n\n<jacket>\n{text}\n</jacket>")
    return clean(call(model, DRAFT_SYS, user, label, paid))


def revise(model, text, notes, brief, paid, label, bank=()):
    offer = ""
    if bank:
        offer = ("\n\nLINE BANK — sentences the panel admired in other writers' drafts. "
                 "Optional: adopt at most ONE, adapted if you like, only if it makes your "
                 "jacket better. If you adopt one, add a last line after </jacket>: "
                 "ADOPTED: L<n>\n" + "\n".join(f"L{i + 1}. {ln}" for i, (_, ln) in enumerate(bank)))
    user = (f"{brief}\n\nThe panel's notes on your jacket:\n{notes}{offer}\n\nRevise it. "
            f"Keep what they praised.\n\n<jacket>\n{text}\n</jacket>")
    raw = call(model, DRAFT_SYS, user, label, paid)
    m = re.search(r"ADOPTED:\s*L(\d+)", raw.split("</jacket>")[-1] if "</jacket>" in raw else "")
    adopted = int(m.group(1)) - 1 if m and 0 < int(m.group(1)) <= len(bank) else None
    return clean(raw), adopted


def judge(model, cands, brief, paid, label):
    order = list(cands)
    random.Random(label).shuffle(order)
    alias = {f"C{i + 1}": cid for i, cid in enumerate(order)}
    body = "\n\n".join(f"### C{i + 1}\n{cands[cid]}" for i, cid in enumerate(order))
    raw = call(model, JUDGE_SYS, f"{brief}\n\n{RUBRIC}\n\n===== CANDIDATES =====\n{body}",
               label, paid, policy="jacket-judge")
    m = re.search(r"\{.*\}", raw, re.S)
    try:
        data = json.loads(m.group(0)) if m else {}
    except json.JSONDecodeError:
        data = {}
    rank = [alias[c] for c in data.get("ranking", []) if c in alias]
    if len(rank) < len(order) // 2:
        # No usable ranking (e.g. the output cap spent on reasoning): this judge is left
        # out of the round rather than filled in with an arbitrary order.
        return [], {}, raw
    rank += [c for c in order if c not in rank]
    notes = {alias[k]: v for k, v in (data.get("notes") or {}).items() if k in alias}
    lines = [(alias[x["id"]], x["line"].strip()) for x in (data.get("lines") or [])
             if isinstance(x, dict) and x.get("id") in alias and x.get("line")
             and x["line"].strip() in cands[alias[x["id"]]]][:2]
    notes["__lines__"] = lines
    return rank, notes, raw


# ------------------------------------------------------------------- the run
def run(a) -> None:
    v = a.volume
    slots = drafter_slots(a.drafters)
    drafters = {k: DRAFTERS[k] for k, _, _ in slots}
    # Instances (author 2026-12-21): `opus:3` is three drafts by opus. Every instance gets
    # its own angle, dealt round-robin across the models so each model spreads its angles.
    counts = {k: (n or a.angles) for k, n, _ in slots}
    pinned = {k: p for k, _, p in slots if p}
    order, seen = [], {k: 0 for k in counts}
    while any(seen[k] < counts[k] for k in counts):
        for k in counts:
            if seen[k] < counts[k]:
                order.append((k, seen[k])); seen[k] += 1
    if len(order) > len(ANGLES):
        raise SystemExit(f"{len(order)} drafts but only {len(ANGLES)} angles")
    taken = {x - 1 for p in pinned.values() for x in p}
    free = iter(j for j in range(len(ANGLES)) if j not in taken)
    angle_of = {}
    for k, i in order:
        p = pinned.get(k, [])
        angle_of[(k, i)] = ANGLES[p[i] - 1] if i < len(p) else ANGLES[next(free)]
    judges = {k: JUDGES[k] for k in a.judges}
    common = (f"===== BRIEF: Book {v} =====\n{summary(v)}\n\n{rules()}\n\n{readers()}\n\n"
              f"===== PREVIOUS VOLUME'S JACKET (series voice) =====\n{prior_jacket(v)}")
    brief = (common + "\n\n===== THE VOLUME'S MAIN PLOT AND PLAN STRAND (orientation; find "
             f"the rest in the text) =====\n{arc_for_drafters(v)}")
    pt = promise_table(v)
    if pt:
        brief += ("\n\n===== WHAT THIS JACKET MAY PROMISE, AND MUST NOT SPEND (obey it) =====\n"
                  + pt)
    jbrief = (common + "\n\n===== THE VOLUME'S FULL ARC: plot, strands, subplots, outcomes, "
              "and the jacket-promise table (check every promise against it) =====\n"
              f"{arc_section(v)}")
    prose = "" if a.seed else volume_text(v)
    page = words(prose_only(v))
    angles = ANGLES[:a.angles]
    paidlanes = [m for m in list(drafters.values()) + list(judges.values())
                 if not m.startswith(("claude-", "gpt-"))]
    print(f"[jacket] Book {v} · prose ~{len(prose) // 4:,} tokens · drafter brief ~{len(brief) // 4:,} · "
          f"judge brief ~{len(jbrief) // 4:,} · "
          f"{len(order)} drafts ({', '.join(f'{k}×{counts[k]}' for k in counts)}) · judges {', '.join(judges)} · "
          f"rounds {a.rounds} · top {a.top} · paid lanes: {', '.join(paidlanes) or 'none'}")
    if a.dry_run:
        return
    if paidlanes and not a.paid:
        raise SystemExit("paid lanes present; pass --paid only with the author's authorization")
    rd = Path(a.resume).resolve() if a.resume else OUT / f"vol{v}" / datetime.now().strftime("%Y%m%d-%H%M")
    rd.mkdir(parents=True, exist_ok=True)
    cands: dict[str, dict] = {}
    if a.resume:
        # Reuse the round-1 drafts already paid for; re-gate them; judge from round 1.
        for f in sorted(rd.glob("r1-*.md")):
            cid = f.stem
            _, k, i = cid.split("-", 2)
            t = re.sub(r"\n*<!-- gate:.*?-->\s*$", "", f.read_text(), flags=re.S).strip()
            # Seeded runs name drafts r1-<drafter>-<seedid> and the seed r1-seed-<seedid>.
            angle = (angle_of.get((k, int(i) - 1), "") if i.isdigit()
                     else "author seed" if k == "seed" else f"revision of seed {i}")
            cands[cid] = {"drafter": k, "model": "seed" if k == "seed" else drafters.get(k, DRAFTERS[k]),
                          "text": t, "gate": gate(t, page), "warn": warnings(t, page),
                          "angle": angle}
            print(f"  {cid}: {'PASS' if not cands[cid]['gate'] else 'GATE'} (resumed)", flush=True)
        for f in list(rd.glob("r[2-9]-*.md")) + list(rd.glob("judge-*.json")):
            f.rename(f.with_suffix(f.suffix + ".stale"))

    def one(job):
        k, m, i, ang = job
        cid = f"r1-{k}-{i + 1}"
        try:
            t = draft(m, ang, brief, prose, v, a.paid, f"jacket-{cid}")
            errs = gate(t, page)
            if errs:
                t = repair(m, t, errs, brief, a.paid, f"jacket-{cid}-repair")
                errs = gate(t, page)
            return cid, {"drafter": k, "model": m, "text": t, "gate": errs, "angle": ang,
                         "warn": warnings(t, page)}
        except Exception as e:  # noqa: BLE001
            return cid, {"drafter": k, "model": m, "text": "", "gate": [f"failed: {e}"],
                         "angle": ang}

    if a.seed and not a.resume:
        # Seeded run (author 2026-12-18): the seeds compete as they are, and every drafter
        # revises each seed from the brief and the author's direction (no prose read).
        def seeded(job):
            k, m, sid, text = job
            cid = f"r1-{k}-{sid}"
            try:
                t, _ = revise(m, text, f"[author] {a.direction}", brief, a.paid, f"jacket-{cid}")
                errs = gate(t, page)
                if errs:
                    t = repair(m, t, errs, brief, a.paid, f"jacket-{cid}-repair")
                    errs = gate(t, page)
            except Exception as e:  # noqa: BLE001
                t, errs = "", [f"failed: {e}"]
            return cid, {"drafter": k, "model": m, "text": t, "gate": errs,
                         "angle": f"revision of seed {sid}", "warn": warnings(t, page)}
        seeds = {}
        for f in a.seed:
            sid = Path(f).stem.replace("-", "")
            seeds[sid] = Path(f).read_text().strip()
            cid = f"r1-seed-{sid}"
            cands[cid] = {"drafter": "seed", "model": "seed", "text": seeds[sid],
                          "gate": gate(seeds[sid], page), "angle": "author seed",
                          "warn": warnings(seeds[sid], page)}
            (rd / f"{cid}.md").write_text(seeds[sid] + "\n")
            print(f"  {cid}: {'PASS' if not cands[cid]['gate'] else 'GATE ' + '; '.join(cands[cid]['gate'])}")
        with ThreadPoolExecutor(max_workers=6) as pool:
            for cid, c in pool.map(seeded, [(k, m, sid, t) for k, m in drafters.items()
                                            for sid, t in seeds.items()]):
                cands[cid] = c
                (rd / f"{cid}.md").write_text(c["text"] + "\n")
                print(f"  {cid}: {'PASS' if not c['gate'] else 'GATE ' + '; '.join(c['gate'])[:120]}")
    jobs = [] if (a.resume or a.seed) else [(k, drafters[k], i, angle_of[(k, i)])
                                            for k, i in order]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for cid, c in pool.map(one, jobs):
            cands[cid] = c
            (rd / f"{cid}.md").write_text(c["text"] + ("\n\n<!-- gate: " + "; ".join(c["gate"]) + " -->"
                                                       if c["gate"] else "") + "\n")
            print(f"  {cid}: {'PASS' if not c['gate'] else 'GATE ' + '; '.join(c['gate'])[:120]}"
                  + (f"  (warn: {'; '.join(c.get('warn', []))[:100]})" if c.get("warn") else ""))
    pool_ids = [c for c, x in cands.items() if not x["gate"]]
    history = []
    for r in range(1, a.rounds + 1):
        if not pool_ids:
            raise SystemExit("no candidate passed the gate")
        field = {c: cands[c]["text"] for c in pool_ids}
        with ThreadPoolExecutor(max_workers=len(judges)) as pool:
            res = list(pool.map(lambda jk: (jk, *judge(judges[jk], field, jbrief, a.paid,
                                                       f"jacket-judge-r{r}-{jk}")), judges))
        points = {c: 0 for c in field}
        perjudge = {}
        notes_by = {c: [] for c in field}
        for jk, rank, notes, raw in res:
            (rd / f"judge-r{r}-{jk}.json").write_text(raw)
            if not rank:
                print(f"  judge {jk}: no usable ranking, left out of round {r}", flush=True)
                continue
            n = len(rank)
            perjudge[jk] = {c: n - i for i, c in enumerate(rank)}
            for c, p in perjudge[jk].items():
                points[c] += p
            for c, nt in notes.items():
                if c == "__lines__":
                    continue
                notes_by[c].append(f"[{jk}] {json.dumps(nt, ensure_ascii=False)}")
        # A promise two judges call unkept bars promotion (author 2026-12-18: the jacket
        # must not promise what the volume does not deliver); revision can fix it.
        unkept = {c: sum(1 for jk, _, nt, _ in res if (nt.get(c) or {}).get("unkept"))
                  for c in field}
        ranked = sorted(points, key=lambda c: -points[c])
        top = [c for c in ranked if unkept[c] < 2][:a.top] or ranked[:1]
        for c in ranked:
            if unkept[c] >= 2:
                print(f"  {c}: unkept promise (judges {unkept[c]}/{len(judges)}), not promoted")
        noms: dict[tuple, int] = {}
        for jk, rank, notes, raw in res:
            for c, ln in notes.get("__lines__", []):
                if c not in top and not shared(words(ln), page, 6):
                    noms[(c, ln)] = noms.get((c, ln), 0) + 1
        bank = sorted(noms, key=lambda k: (-noms[k], -points[k[0]]))
        bank = [k for k in bank if noms[k] >= 2][:4] or bank[:3]
        history.append({"round": r, "points": points, "perjudge": perjudge, "promoted": top,
                        "bank": [{"from": c, "model": cands[c]["model"], "line": ln,
                                  "noms": noms[(c, ln)]} for c, ln in bank]})
        print(f"[round {r}] " + " · ".join(f"{c}={points[c]}" for c in ranked))
        if r == a.rounds:
            break
        new = []

        def rv(c):
            x = cands[c]
            nid = f"r{r + 1}-{x['drafter']}-{c.split('-')[-1]}"
            try:
                t, ad = revise(x["model"], x["text"], "\n".join(notes_by[c]), brief, a.paid,
                               f"jacket-{nid}", bank)
                errs = gate(t, page)
            except Exception as e:  # noqa: BLE001
                t, errs, ad = "", [f"failed: {e}"], None
            return nid, {**x, "text": t, "gate": errs, "parent": c,
                         "adopted": None if ad is None else {"from": bank[ad][0],
                                                             "model": cands[bank[ad][0]]["model"],
                                                             "line": bank[ad][1]}}

        to_revise = [c for c in top if cands[c]["drafter"] != "seed"]
        with ThreadPoolExecutor(max_workers=max(1, len(to_revise))) as pool:
            for nid, c in pool.map(rv, to_revise):
                cands[nid] = c
                (rd / f"{nid}.md").write_text(c["text"] + "\n")
                if not c["gate"]:
                    new.append(nid)
                print(f"  {nid}: {'PASS' if not c['gate'] else 'GATE ' + '; '.join(c['gate'])[:120]}")
        pool_ids = top + new  # a revision competes with its own parent
    final = history[-1]["promoted"]
    md = [f"# Jacket tournament — Book {v} — {rd.name}\n"]
    for c in final:
        md.append(f"## {c} ({cands[c]['model']}; {cands[c]['angle']})\n\n{cands[c]['text']}\n")
    md.append("## Rounds\n")
    for h in history:
        md.append(f"- round {h['round']}: " + ", ".join(f"{c} {p}" for c, p in
                                                       sorted(h['points'].items(), key=lambda x: -x[1])))
    md.append("\n## Line bank\n")
    for h in history[:-1]:
        for b in h.get("bank", []):
            md.append(f"- round {h['round']} · {b['model']} ({b['from']}, {b['noms']} judges): {b['line']}")
    for c, x in cands.items():
        if x.get("adopted"):
            md.append(f"- adopted by {c} ({x['model']}) from {x['adopted']['model']}: {x['adopted']['line']}")
    (rd / "finalists.md").write_text("\n".join(md) + "\n")
    (rd / "run.json").write_text(json.dumps({"volume": v, "candidates": cands,
                                             "history": history, "judges": judges}, indent=1))
    update_ledger(rd.name, v, cands, history, judges)
    print(f"wrote {(rd / 'finalists.md').relative_to(REPO)}")
    print_ledger()


def update_ledger(run_id, v, cands, history, judges):
    L = json.loads(LEDGER.read_text()) if LEDGER.exists() else {"runs": [], "models": {}}
    M = L["models"]
    for c, x in cands.items():
        m = M.setdefault(x["model"], {"entered": 0, "gate_fail": 0, "promoted": {},
                                      "finalist": 0, "picked": 0, "judge_points": {}})
        m["entered"] += 1
        m["gate_fail"] += bool(x["gate"])
    for h in history:
        for c in h["promoted"]:
            m = M[cands[c]["model"]]
            m["promoted"][str(h["round"])] = m["promoted"].get(str(h["round"]), 0) + 1
        for jk, pts in h["perjudge"].items():
            for c, p in pts.items():
                jp = M[cands[c]["model"]]["judge_points"].setdefault(judges[jk], [0, 0])
                jp[0] += p
                jp[1] += 1
    for c in history[-1]["promoted"]:
        M[cands[c]["model"]]["finalist"] += 1
    for h in history[:-1]:   # the last round's bank is never offered
        for b in h.get("bank", []):
            M[b["model"]]["banked"] = M[b["model"]].get("banked", 0) + 1
    for x in cands.values():
        if x.get("adopted"):
            src = M[x["adopted"]["model"]]
            src["adopted"] = src.get("adopted", 0) + 1
    L["runs"].append({"run": run_id, "volume": v, "finalists": history[-1]["promoted"]})
    LEDGER.parent.mkdir(parents=True, exist_ok=True)
    LEDGER.write_text(json.dumps(L, indent=1))


def print_ledger():
    if not LEDGER.exists():
        print("(no ledger yet)")
        return
    M = json.loads(LEDGER.read_text())["models"]
    print("\nLEDGER  model · entered · gate-fail · promoted by round · finalist · picked · "
          "lines banked/adopted by others · mean points per judge (own vendor marked *)")
    for model, m in sorted(M.items()):
        jp = ", ".join(f"{j}{'*' if vendor(j) == vendor(model) else ''} "
                       f"{p / n:.1f}" for j, (p, n) in m["judge_points"].items() if n)
        print(f"  {model:26} {m['entered']:3} {m['gate_fail']:3}  {m['promoted']}  "
              f"{m['finalist']}  {m['picked']}  lines banked {m.get('banked', 0)} / "
              f"adopted {m.get('adopted', 0)}  {jp}")


def pick(run_dir: str, cid: str) -> None:
    rd = Path(run_dir)
    run = json.loads((rd / "run.json").read_text())
    model = run["candidates"][cid]["model"]
    L = json.loads(LEDGER.read_text())
    L["models"][model]["picked"] += 1
    L["runs"].append({"run": rd.name, "volume": run["volume"], "picked": cid, "model": model})
    LEDGER.write_text(json.dumps(L, indent=1))
    print(f"recorded pick {cid} ({model})")


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--volume", type=int)
    ap.add_argument("--drafters", nargs="+", default=DEFAULT_DRAFTERS,
                    help=f"models, optionally with an instance count: opus:3 sol:3 kimi:2 "
                         f"(choices: {', '.join(DRAFTERS)}; a bare name takes --angles)")
    ap.add_argument("--judges", nargs="+", default=DEFAULT_JUDGES, choices=list(JUDGES))
    ap.add_argument("--seed", nargs="+", metavar="FILE",
                    help="seeded run: these jackets enter round 1 as candidates, and every "
                         "drafter revises each one (no full-volume read; cheap)")
    ap.add_argument("--direction", default="",
                    help="the author's direction for a seeded run's revisions")
    ap.add_argument("--angles", type=int, default=2)
    ap.add_argument("--rounds", type=int, default=3)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--paid", action="store_true",
                    help="allow OpenRouter lanes (author-authorized runs only)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pick", nargs=2, metavar=("RUN_DIR", "CANDIDATE"))
    ap.add_argument("--ledger", action="store_true")
    ap.add_argument("--resume", metavar="RUN_DIR",
                    help="reuse a run's round-1 drafts; re-gate and judge from round 1")
    a = ap.parse_args()
    if a.ledger:
        return print_ledger()
    if a.pick:
        return pick(*a.pick)
    if not a.volume:
        ap.error("--volume is required")
    run(a)


if __name__ == "__main__":
    main()
