#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex", "google-genai"]
# ///
"""Capture DAG — cold-reader-model persona reads of Volume 1.

One run per chapter: chapter N is read with the reader's OWN carry-forward
checkpoint ck-ch<B> (B = decade boundary below N) + raw prose of chapters
B+1..N-1 + chapter N (e.g. ch25 = own ck-ch020 + raw ch021-024 + ch025).
Every 10 chapters the reader MINTS its own carry-forward from: prior
checkpoint + the decade's raw prose + its own gate notes. Each reader
(persona x model) mints its own checkpoints — persona memory IS the
instrument. A STOP gate ends the reader permanently (later chapters skipped).

Sequential per reader (correct STOP semantics); readers run in parallel.
Restartable: existing gates/checkpoints are skipped.

Usage:
  tools/capture_dag.py --to 16 --fresh --paid-ok      # the default lanes (config [capture])
  tools/capture_dag.py --models gpt-5.6-sol claude-sonnet-5-5 --to 16 --fresh   # narrowed, free
  tools/capture_dag.py --lane kimi-k3.1-pro:fsog-refugee --to 16 --fresh --paid-ok   # named only
  tools/capture_dag.py --lane gpt-5.6-sol:queer-woman --with-defaults --to 16 --fresh --paid-ok
  tools/capture_dag.py --assemble                      # build <persona>--volume-dag.md records
"""
from __future__ import annotations

import argparse
import hashlib
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))

import capture_gate  # noqa: E402  (the shared gate-field parser)
import checkpoint_bundle  # noqa: E402
import authorship_audit  # noqa: E402  (run_claude, CLAUDE_PREFIX)
import cold_read_config  # noqa: E402  (rosters + OpenRouter map — the single source)
import chapter_dates  # noqa: E402  (the stable chapter-date source)

PANEL_ROOT = REPO / "reviews" / "capture-panel"
PROTOCOL = "capture-dag-v2-rich"
# Experiment lanes (set from --experiment / --dated in main). An experiment writes
# under split-experiments/<name>/, outside the */dag/* glob capture_stats reads,
# so it can never mix into the real capture record. DATED adds the reader-facing
# date lines from chapter_dates (weekday, month, day; never the year). The real
# lanes read dated by default (author ruling 2026-10-25: the book ships with
# date lines; the dated experiment arm was promoted to the real lanes). Quiet
# section days are omitted, exactly as in the epub.
EXPERIMENT: str | None = None
DATED = False
# The default persona and the default lanes live in ensemble-config.toml [capture]
# (author ruling 2026-11-21, superseding the 2026-10-10 "Standing TWO"): a bare run
# reads every [capture].models reader as `default_persona` (romance-graduate). Any
# other (model, persona) pair runs only when named in full with --lane; see
# resolve_lanes(). `fsog-refugee` stays selectable that way.
PERSONAS = [cold_read_config.capture_default_persona()]
# Still selectable, never default: consent-sensitive is ON REQUEST (free-sample runs
# and any run touching the reveal chapters); romantasy-refugee for the volume-close
# calibration only; relationship-first and line-editor on request. v1 persona texts:
# personas/archive/.
# RETIRED from running (author ruling 2026-09-12): `dark-romance-control` is the
# WRONG reader — a book that captures her is failing the repel goal, so her STOPs
# were the success condition. She has delivered it (opus STOPPED at ch021, sol at
# ch006), and the lanes that didn't stop sat permanently behind, making every
# "catch up to chapter N" scope cost more than the signal was worth. Do not run
# her again. She stays in ALL_PERSONAS so a run that names her fails loudly.
# 2026-09-26: her gates, checkpoints and STOPPED markers were erased from the
# tree (author ruling; git history keeps them), so --assemble no longer applies.
# relationship-first retired 2026-12-19 (author): its job is covered by the era-2 HOW YOU READ paragraphs.
RETIRED_PERSONAS = ["dark-romance-control", "relationship-first"]
# Every persona but the default runs only as a named --lane.
ALL_PERSONAS = ["romance-graduate", "fsog-refugee", "consent-sensitive",
                "line-editor", "romantasy-refugee", "queer-woman", "literary-erotica",
                # Persona era 2 (author 2026-12-18): written blind (no book context) and
                # merged across models; gates in their own directories, never compared
                # with era-1 gates (SPEC "Persona era 2").
                "rom-grad-straight", "rom-grad-bicurious", "hetero-man",
                "romance-restless", "sapphic-reader", "romantasy", "dark-romance", "lit-erotica", "poly-romance"] + RETIRED_PERSONAS
DECADE = 10


def volume_one_count() -> int:
    return len(checkpoint_bundle.volume_scenes.volume_one_slugs(drafted_only=True))


def slugs() -> list[str]:
    """The full drafted cross-volume sequence (Vol 1, then Vol 2, then Vol 3),
    so a reader can be run on past the Volume 1 boundary. `--to` bounds the run
    and defaults to `N_CH` = the drafted Volume 1 length, so a bare invocation
    still reads Volume 1 only."""
    return checkpoint_bundle.reader_slugs()


N_CH = volume_one_count()


def boundary(n: int) -> int:
    return ((n - 1) // DECADE) * DECADE


# Personas that read through their own frame (author ruling 2026-09-29): the
# line-editor keeps the reader voice but adds a verbatim NOTES block and a
# WHAT I'VE MARKED section in her mint, so a flagged line can live in summary memory.
PERSONA_FRAMES = {"line-editor": ("core-line.md", "core-line-mint.md")}


def sysprompt(persona: str, frame: str) -> tuple[str, str]:
    core = (PANEL_ROOT / "prompts" / frame).read_text(encoding="utf-8")
    pers = (PANEL_ROOT / "personas" / f"{persona}.md").read_text(encoding="utf-8")
    text = core.rstrip() + "\n\n" + pers.strip() + "\n"
    return text, hashlib.sha256(text.encode()).hexdigest()[:12]


def dag_dir(model_id: str, persona: str) -> Path:
    return v3_root(model_id) / persona


def variant_tag() -> str:
    if not EXPERIMENT:
        return " · dated" if DATED else " · undated"
    return f" · experiment {EXPERIMENT}" + (" · dated" if DATED else " · undated")


def gate_path(d: Path, n: int) -> Path:
    return d / f"gate-ch{n:03d}.md"


def ck_path(d: Path, b: int) -> Path:
    return d / f"ck-ch{b:03d}.md"


# Volume progress (author ruling 2026-12-24): a reader holding a book knows where she is
# in it, and reads a slow chapter at 95% differently from one at 20%, and a volume's
# last chapter as an ending. Volumes listed in [capture].progress_volumes show a
# progress line above each chapter header; a volume's last chapter also asks for an
# ENDING score. Off for volumes still being drafted (the denominator would move).
PROGRESS_ERA = "progress-v1"
_VOLUME_WORDS = {1: "ONE", 2: "TWO", 3: "THREE", 4: "FOUR", 5: "FIVE"}


def progress_volumes() -> set[int]:
    return set(cold_read_config.load_config()["capture"].get("progress_volumes", []))


def progress_position(i: int) -> tuple[int, int, int] | None:
    """(volume, chapter within volume, volume length) when progress is on, else None."""
    s = slugs()[i - 1]
    vol = checkpoint_bundle.volume_scenes.volume_of(s)
    if vol not in progress_volumes():
        return None
    vs = [x for x in slugs() if checkpoint_bundle.volume_scenes.volume_of(x) == vol]
    return vol, vs.index(s) + 1, len(vs)


def progress_line(i: int) -> str:
    pos = progress_position(i)
    if not pos:
        return ""
    vol, k, t = pos
    line = (f"===== VOLUME {_VOLUME_WORDS.get(vol, vol)} · chapter {k} of {t} "
            f"({round(100 * k / t)}%)")
    if k == t:
        line += " · the last chapter of this volume"
    return line + " =====\n"


def is_volume_close(i: int) -> bool:
    pos = progress_position(i)
    return bool(pos) and pos[1] == pos[2]


def vol_path(d: Path, n: int) -> Path:
    """The volume file beside a volume close's gate (author ruling 2026-12-24): a
    separate call after the chapter gate, so the chapter reaction stays about the
    chapter. `.vol.md` sorts right after its gate. Never carried forward into later
    reads, never part of staleness, never counted as a chapter gate."""
    return d / f"gate-ch{n:03d}.vol.md"


def next_jacket(n: int) -> tuple[int, str]:
    vol = checkpoint_bundle.volume_scenes.volume_of(slugs()[n - 1])
    _opening, packet = checkpoint_bundle.volume_packet(vol + 1)
    return vol + 1, packet


def vol_ask(n: int) -> str:
    vol = checkpoint_bundle.volume_scenes.volume_of(slugs()[n - 1])
    nxt, packet = next_jacket(n)
    vs = [i + 1 for i, x in enumerate(slugs())
          if checkpoint_bundle.volume_scenes.volume_of(x) == vol]
    first = vs[0]
    span = (f"Volume {_VOLUME_WORDS.get(vol, vol).title()} ran from chapter {first}, "
            f"{checkpoint_bundle.display_title(slugs()[first - 1])}, to chapter {vs[-1]}; "
            "judge only those chapters as this volume. ")
    parts = []
    if packet:
        parts.append(f"===== THE NEXT VOLUME'S JACKET =====\n\n{packet}\n")
    # vol-ask v2 (author 2026-12-28): the v1 ask ("which stretch carried you and which
    # sagged") presumed a sag, so every reader named one. v2 makes "none" a full answer,
    # sorts each sag by kind (chapter / pattern / passage), asks whether the reader's own
    # chapter reaction registered it then or only in hindsight, and asks for repetition
    # that built as well as wore. SAG and BUILT lines are parseable for cross-vendor counts.
    parts.append(
        f"You have finished Volume {_VOLUME_WORDS.get(vol, vol).title()}. " + span
        + "This is not a chapter gate. Write a VOLUME REACTION of about 200-400 words, in your "
        "voice: how this volume landed against its jacket's promise, which stretches carried "
        "you, and what does or doesn't pull you into the next volume"
        + (", given its jacket above" if packet else "") + ".\n\n"
        "Then say whether any stretch lost you. \"None\" is a complete answer; do not invent a "
        "sag to have something to say. For each stretch that did lose you, look at WHAT I SAID: "
        "did your reaction at the time register it, or do you only see it now, looking back "
        "over the whole volume? Both count; say which. And name its kind:\n"
        "- chapter: a chapter that didn't earn its place; nothing changed, or it gave you what "
        "you already had\n"
        "- pattern: a shape that came round more than once across chapters and wore thin on its "
        "later returns\n"
        "- passage: a stretch inside a chapter that ran long\n\n"
        "Repetition can also build. Name any shape that came round more than once and got "
        "stronger each time.\n\n"
        "Then these lines, and nothing after them:\n"
        "SAG: chapter numbers | chapter, pattern or passage | skim, pause or quit | then or "
        "hindsight | a few words what. One SAG line per stretch, or the single line SAG: none. "
        "(skim = you skimmed or wanted to; pause = you'd have put it down for the night; "
        "quit = you nearly quit the book)\n"
        "BUILT: chapter numbers | a few words what repeated and grew. One BUILT line per shape, "
        "or the single line BUILT: none.\n"
        "ENDING: 0-10, how well the last chapter lands as the end of this volume and makes "
        "you open the next, then a few words why\n"
        "VOLUME: 0-10, this volume as a whole, then a few words why")
    return "\n".join(parts)


VOL_ASK_VERSION = "vol-ask-v2"
VOL_SCORE_RE = {k: re.compile(rf"(?im)^\W*{k}\W*:\W*\d") for k in ("ENDING", "VOLUME")}
VOL_LINE_RE = {k: re.compile(rf"(?im)^\W*{k}\W*:\W*\S") for k in ("SAG", "BUILT")}


def vol_problem(raw: str) -> str | None:
    if len(raw.split()) < 60:
        return "too short"
    missing = [k for k, r in {**VOL_LINE_RE, **VOL_SCORE_RE}.items() if not r.search(raw)]
    return f"missing {', '.join(missing)}" if missing else None


def run_volume_ask(d: Path, model_id: str, persona: str, agent_fn, n: int,
                   read_sys: str, read_sha: str) -> None:
    """The volume call: the same memory and chapter as the gate read, the reader's own
    gate as her previous turn, then the next volume's jacket and the volume question."""
    import cold_read
    prompt, prov = read_prompt_v3(d, model_id, persona, n)
    said = strip_header(gate_path(d, n).read_text(encoding="utf-8")).strip()
    if LAYOUT == "chat" and MEMORY != "full":
        prompt += (cold_read.TURN_MARK.format(role="assistant") + said
                   + cold_read.TURN_MARK.format(role="user") + vol_ask(n))
    else:
        prompt += ("\n\n===== WHAT I SAID about that chapter =====\n\n" + said
                   + "\n\n" + vol_ask(n))
    label = f"{lane_name(model_id)}·{persona}·ch{n:02d}·vol"
    raw = call_with_retry(agent_fn, read_sys, prompt, label, vol_problem, d, n, "volume")
    nxt, packet = next_jacket(n)
    write_doc(vol_path(d, n),
              f"*{PROTOCOL_V3}-{MEMORY} · volume ch{n:03d} · {lane_name(model_id)} · {persona} · "
              f"prompt-sha {read_sha} · prose-sha {chapter_sha(n)}{variant_tag()} · {prov} · "
              f"{PROGRESS_ERA} · {VOL_ASK_VERSION} · next jacket {'volume ' + str(nxt) if packet else 'none'} · "
              f"{date.today().isoformat()}*", raw)
    print(f"  volume {label} (~{len(prompt) // 4} tokens in)", flush=True)


def chapter_block(i: int) -> str:
    s = slugs()[i - 1]
    head = (progress_line(i)
            + f"===== CHAPTER {i}: {checkpoint_bundle.display_title(s)} =====\n\n")
    body = (checkpoint_bundle.reader_chapter_text(s) if DATED
            else checkpoint_bundle.clean_scene_text(s))
    return f"{head}{body}\n"


def chapter_sha(i: int) -> str:
    """Short hash of chapter i's clean text — what a reader actually read."""
    return hashlib.sha256(
        checkpoint_bundle.clean_scene_text(slugs()[i - 1]).encode()).hexdigest()[:12]


GATE_HEADER_RE = re.compile(
    r"gate ch(\d{3}).*?(?:prose-sha ([0-9a-f]{12}))?(?:\s|·|\*|$)")


def recorded_prose_sha(gate_file: Path) -> str | None:
    """The prose-sha a gate recorded, or None for gates written before tracking."""
    try:
        head = gate_file.read_text(encoding="utf-8").split("\n", 1)[0]
    except OSError:
        return None
    m = re.search(r"prose-sha ~?([0-9a-f]{12})", head)
    return m.group(1) if m else None


def stale_report(lanes: list[tuple[str, str]], to_n: int) -> dict:
    """Classify existing gates against current prose. Never blocks — this is a warning.

    Three tiers, because they matter very differently for a style edit:
      direct      — this gate's OWN chapter changed; the reaction is to text that is gone
      window      — a chapter in this gate's raw window (B+1..N-1) changed
      checkpoint  — a changed chapter fed this gate's ck-ch<B> mint
    Each change is sized and labelled by tools/prose_scope.py (author 2026-12-20): a
    change the author marked `Prose-Scope: cosmetic` counts as no change; `local` (a cut or
    swap nothing later leans on) flags the chapter's own gates only; `plant` keeps the chapter's own gates current but
    flags the gates downstream of it, up to its payoff chapter if it names one.
    """
    import prose_scope
    current = {}
    for n in range(1, min(to_n, len(slugs())) + 1):
        try:
            current[n] = chapter_sha(n)
        except Exception:
            pass
    unverifiable = 0
    gates, worst = [], {}
    for m, p in lanes:
        d = dag_dir(m, p)
        if not d.is_dir():
            continue
        for n in range(1, to_n + 1):
            gp = gate_path(d, n)
            if not gp.exists():
                continue
            rec = recorded_prose_sha(gp)
            scope = None
            if rec is None:
                unverifiable += 1
            elif n in current and rec != current[n]:
                a = prose_scope.assess_read(slugs()[n - 1], rec)
                scope = a["scope"]
                if n not in worst or prose_scope.RANK[scope] > prose_scope.RANK[worst[n]["scope"]]:
                    worst[n] = a
            gates.append((m, p, n, rec, scope))
    tiers = {"direct": 0, "accepted": 0, "window": 0, "checkpoint": 0}
    for _m, _p, n, rec, scope in gates:
        b = boundary(n)
        hits = [c for c, a in worst.items() if c < n and prose_scope.affects_after(a, n)]
        if scope is not None and prose_scope.own_read_current({"scope": scope}):
            tiers["accepted"] += 1
        elif scope is not None:
            tiers["direct"] += 1
        elif any(b < c for c in hits):
            tiers["window"] += 1
        elif hits:
            tiers["checkpoint"] += 1
    return {"changed_chapters": sorted(worst), "assess": worst, "tiers": tiers,
            "unverifiable": unverifiable, "gates": len(gates)}


def print_stale_report(rep: dict) -> None:
    import prose_scope
    if rep["unverifiable"]:
        print(f"  note: {rep['unverifiable']} gate(s) predate prose-sha tracking "
              f"— staleness unverifiable for those", flush=True)
    if not rep["changed_chapters"]:
        if rep["gates"] and not rep["unverifiable"]:
            print("  prose check: all existing gates match current chapter text",
                  flush=True)
        return
    print("  PROSE CHANGED since some gates were read (size · scope · commits):", flush=True)
    for c in rep["changed_chapters"]:
        print(f"    ch{c:03d} {slugs()[c - 1]}: {prose_scope.describe(rep['assess'][c])}",
              flush=True)
    t = rep["tiers"]
    print(f"    accepted   {t['accepted']:5}  own chapter changed, labelled cosmetic/plant "
          f"(no re-read)", flush=True)
    print(f"    direct     {t['direct']:5}  own chapter changed, local, revision or unlabelled "
          f"(re-read if substantive)", flush=True)
    print(f"    window     {t['window']:5}  a plant/revision/unlabelled chapter sat in the "
          f"raw window", flush=True)
    print(f"    checkpoint {t['checkpoint']:5}  …fed the carry-forward (usually ignorable "
          f"unless it is a plant later chapters lean on)", flush=True)
    print("    proceeding — re-read a chapter with `--to <N> --fresh`; label edits with a "
          "`Prose-Scope:` commit trailer (tools/prose_scope.py)", flush=True)


def jacket_block(n: int) -> str:
    """The jacket of the volume the reader is currently holding.

    Volume-aware since 2026-09-19, when this DAG first ran past Volume One.
    `jacket_packet()` returns Volume One's copy unconditionally, so a persona
    crossing into Book Two would have been told it was still reading *A
    Polite Invitation* for all 23 chapters. These gates reason against the
    jacket explicitly — a ch020 reaction quotes the tagline by name — so the
    wrong cover corrupts exactly the judgement the instrument measures.

    Unlike the cold-read lane, which shows a volume packet once at that
    volume's opening chapter, the capture reader is holding the book, so the
    current volume's jacket rides every prompt. Volume One output is
    unchanged: volume_packet(1) is byte-identical to jacket_packet()."""
    vol = checkpoint_bundle.volume_scenes.volume_of(slugs()[n - 1])
    _opening, packet = checkpoint_bundle.volume_packet(vol)
    if not packet:
        raise SystemExit(
            f"no jacket packet for volume {vol} in volume-packets.toml — "
            "add one; never substitute another volume's packet"
        )
    return f"===== THE JACKET =====\n\n{packet}\n"


def read_prompt(d: Path, n: int) -> str:
    b = boundary(n)
    parts = [jacket_block(n)]
    if b:
        ck = ck_path(d, b).read_text(encoding="utf-8")
        parts.append(f"===== YOUR CARRY-FORWARD NOTES (written after chapter {b}) "
                     f"=====\n\n{ck}\n")
    if n - 1 > b:
        parts.append("===== RECENT CHAPTERS (raw, still fresh) =====\n")
        for i in range(b + 1, n):
            parts.append(chapter_block(i))
    parts.append("===== THE NEW CHAPTER =====\n")
    parts.append(chapter_block(n))
    parts.append(f"Read chapter {n} and produce your REACTION, then your single "
                 "gate block.")
    return "\n".join(parts)


def mint_prompt(d: Path, n: int) -> str:
    b = boundary(n)  # previous boundary (n is a multiple of 10 -> b = n-10)
    parts = [jacket_block(n)]
    if b:
        parts.append(f"===== YOUR PREVIOUS CARRY-FORWARD NOTES (after chapter {b}) "
                     f"=====\n\n{ck_path(d, b).read_text(encoding='utf-8')}\n")
    parts.append("===== CHAPTERS YOU JUST READ =====\n")
    for i in range(b + 1, n + 1):
        parts.append(chapter_block(i))
    parts.append("===== YOUR OWN GATE NOTES FOR THEM =====\n")
    for i in range(b + 1, n + 1):
        parts.append(gate_path(d, i).read_text(encoding="utf-8"))
    parts.append(f"\nWrite your carry-forward notes through chapter {n} now.")
    return "\n".join(parts)


# ---------------------------------------------------------------------------
# Memory v3 (author ruling 2026-11-01): no summary of a summary.
#
# The chain mint above re-summarises its own previous summary every decade, in the
# persona's voice, and by ck-ch050 the bench night was one line. v3 splits memory:
#   facts   — the cold-read lane's grounded checkpoint (one hop from raw prose,
#             spec-blind extractor), or in `full` mode the raw book itself;
#   persona — her own words, never re-summarised: every reaction verbatim for the
#             current volume, the gate blocks verbatim for earlier volumes, and a
#             LEDGER (fears, loves, grudges, suspicions, waiting-fors) that code
#             folds from the per-gate LEDGER deltas.
# v3 gates live in dag/ (dag-full/). The chain era's gates were removed from the tree
# at 3b27cd07 (in git at f1c719a5) and v3 moved from dag-v3/ to dag/; --memory chain and
# --borrow-history are retired with them. SPEC "Memory v3".
MEMORY = "chain"
BORROW = False
# Prompt layout (author 2026-12-20, cost trial). "blocked" is the v3 order: WHAT I SAID
# (all of this volume), LEDGER, then RECENT CHAPTERS, then the new chapter — the growing
# and changing blocks sit early, so no two calls share a long prefix. "interleaved" keeps
# the same information but makes each decade an append-only transcript (stable memory
# first; then chapter B+1, her reaction; chapter B+2, her reaction; …; the changing
# LEDGER and the new chapter last), so a provider's prompt cache can bill the repeated
# prefix at its cached rate. Still one call per chapter; nothing after chapter N is seen.
LAYOUT = "blocked"
# Transport for gemini-* lanes (2026-12-20): "openrouter" (default) or "google" (the
# Gemini API directly, GEMINI_API_KEY; implicit prompt caching).
ROUTE = "openrouter"
# Gemini-direct thinking level (None = model default, the tested setting).
GOOGLE_THINKING: str | None = None
# Donor-history trial (author ruling 2026-12-12, SPEC "Borrowed history for new-model
# trials"): `--borrow-from DONOR` with one named `--lane MODEL:PERSONA` reads as MODEL,
# writes to <MODEL>-on-<DONOR>/dag/<PERSONA>/, and takes any earlier chapter the lane has
# not read itself (WHAT I SAID and LEDGER deltas) from DONOR's own lane, same persona.
DONOR: str | None = None


def lane_name(model_id: str) -> str:
    return f"{model_id}-on-{DONOR}" if DONOR else model_id


def donor_dir(persona: str) -> Path:
    return PANEL_ROOT / DONOR / ("dag-full" if MEMORY == "full" else "dag") / persona


def ranges(ns: list[int]) -> str:
    out, i = [], 0
    while i < len(ns):
        j = i
        while j + 1 < len(ns) and ns[j + 1] == ns[j] + 1:
            j += 1
        out.append(f"ch{ns[i]:03d}" + (f"..ch{ns[j]:03d}" if j > i else ""))
        i = j + 1
    return ",".join(out)
PROTOCOL_V3 = "capture-dag-v3"
LEDGER_KINDS = {"FEAR": "F", "LOVE": "L", "GRUDGE": "G", "SUSPICION": "S", "WAITING": "W"}
OPEN_STATUSES = {"DEEPENED", "SHIFTED"}
SETTLED_STATUSES = {"CONFIRMED", "DISPROVED", "RESOLVED", "FORGIVEN", "ANSWERED", "FADED"}
_KIND = "|".join(LEDGER_KINDS)
_STATUS = "|".join(sorted(OPEN_STATUSES | SETTLED_STATUSES))
LEDGER_HEAD_RE = re.compile(r"(?im)^\W*LEDGER\W*$")
ADD_RE = re.compile(rf"(?i)^\W*\+\s*\**({_KIND})\**\s*[:\-—–]\s*(.+)$")
UPDATE_RE = re.compile(rf"(?i)^\W*~\s*\[?([A-Za-z]\d+\.\d+)\]?\s+\**({_STATUS})\**\s*[:\-—–]\s*(.+)$")
SEED_RE = re.compile(rf"(?i)^\W*\+\s*\**({_KIND})\**\s*\(ch\s*(\d+)\)\s*"
                     rf"(?:\**({_STATUS})\**\s*ch\s*(\d+))?\s*[:\-—–]\s*(.+)$")
GATE_LINE_RE = re.compile(r"(?m)^\W*GATE\s+\d+")


def v3_root(model_id: str) -> Path:
    sub = "dag-full" if MEMORY == "full" else "dag"
    if EXPERIMENT:
        return PANEL_ROOT / "split-experiments" / EXPERIMENT / lane_name(model_id) / sub
    return PANEL_ROOT / lane_name(model_id) / sub


def fact_model() -> str:
    return str(cold_read_config.load_config()["capture"]["fact_checkpoint"])


def fact_checkpoint(b: int) -> tuple[str, str]:
    """(body, provenance) of the shared grounded checkpoint at boundary b."""
    m = fact_model()
    # "consensus" = the slot-consensus fact memory (tools/fact_consensus.py).
    p = (REPO / "reviews" / "cold-read" / "fact-consensus" / f"ck-ch{b:03d}.md"
         if m == "consensus" else cold_read_config.checkpoint_path(m, b))
    if not p.exists():
        raise RuntimeError(
            f"missing grounded checkpoint {p.relative_to(REPO)} — mint it with "
            f"tools/cold_read_grounded.py (see reviews/cold-read/SPEC.md); "
            "the capture harness never mints facts itself")
    raw = p.read_text(encoding="utf-8")
    stale = fact_stale(b, raw)
    if stale:
        print(f"  STALE FACTS — {p.relative_to(REPO)} was minted from prose that has since "
              f"changed (chapters 1..{b}). A style edit leaves it true; a plot addition does "
              "not (SPEC 'Checkpoint staleness after a plot addition') — re-mint with "
              "tools/checkpoint_extract.py. Proceeding.", flush=True)
    # Facts only (author ruling 2026-11-01): the fact sections, with every sentence the
    # evidence audit did not establish as FACT removed. Her feelings come from her own
    # reactions and ledger, never from the extractor's Impression. The audit runs itself
    # on first use; if it fails, the read proceeds on the unaudited fact sections.
    import checkpoint_audit
    try:
        audit = checkpoint_audit.run_audit(p)
    except Exception as e:  # noqa: BLE001
        print(f"  audit of {p.name} failed ({e}); using unaudited fact sections", flush=True)
        audit = None
    body, note = checkpoint_audit.projection(p, audit)
    return (body, f"ck-ch{b:03d}@{m} ({note})" + (" (stale)" if stale else ""))


_FACT_STALE: dict[int, bool] = {}


def fact_stale(b: int, raw: str) -> bool:
    """Does the checkpoint's recorded bundle-sha256 still match the prose of 1..b?
    The bundle covers every chapter the checkpoint (and its seed) consolidated."""
    if b not in _FACT_STALE:
        recorded = checkpoint_bundle.checkpoint_metadata(raw, "bundle-sha256")
        current = hashlib.sha256(
            checkpoint_bundle.build_reader_bundle(b, start=1).encode()).hexdigest()
        _FACT_STALE[b] = recorded != current
    return _FACT_STALE[b]


def strip_header(text: str) -> str:
    """Drop the harness's provenance line; keep exactly what the reader wrote."""
    lines = text.strip().splitlines()
    if lines and lines[0].startswith("*") and " · gate ch" in lines[0]:
        lines = lines[1:]
    return "\n".join(lines).strip()


def split_ledger(text: str) -> tuple[str, str]:
    """(everything before the LEDGER heading, the LEDGER lines)."""
    heads = list(LEDGER_HEAD_RE.finditer(text))
    if not heads:
        return text.strip(), ""
    h = heads[-1]
    return text[:h.start()].strip(), text[h.end():].strip()


def gate_block(text: str) -> str:
    body, _ = split_ledger(strip_header(text))
    hits = list(GATE_LINE_RE.finditer(body))
    return body[hits[-1].start():].strip() if hits else body


def history_source(d: Path, model_id: str, persona: str, i: int) -> tuple[Path, bool] | None:
    """(gate file for chapter i, borrowed?) — the lane's own v3 gate; failing that, under
    --borrow-from, the donor lane's gate for the same persona; else None."""
    own = gate_path(d, i)
    if own.exists():
        return own, False
    if DONOR:
        lent = gate_path(donor_dir(persona), i)
        if lent.exists():
            return lent, True
    return None


def history(d: Path, model_id: str, persona: str, n: int) -> tuple[str, list[int]]:
    """WHAT I SAID for chapters 1..n-1, plus the chapters that were borrowed."""
    items, borrowed = history_items(d, model_id, persona, n)
    return "\n".join(p for _, p in items), borrowed


def history_items(d: Path, model_id: str, persona: str,
                  n: int) -> tuple[list[tuple[int, str]], list[int]]:
    """history() per chapter: [(i, '--- chapter i: Title ---\\n<reaction>\\n')], borrowed."""
    vol = checkpoint_bundle.volume_scenes.volume_of(slugs()[n - 1])
    parts, borrowed, missing = [], [], []
    for i in range(1, n):
        src = history_source(d, model_id, persona, i)
        if src is None:
            missing.append(i)
            continue
        path, was_borrowed = src
        if was_borrowed:
            borrowed.append(i)
        text = path.read_text(encoding="utf-8")
        title = checkpoint_bundle.display_title(slugs()[i - 1])
        if checkpoint_bundle.volume_scenes.volume_of(slugs()[i - 1]) == vol:
            body, _ = split_ledger(strip_header(text))
        else:
            body = gate_block(text)
        parts.append((i, f"--- chapter {i}: {title} ---\n{body}\n"))
    if missing:
        raise RuntimeError(
            f"no reaction on file for chapter(s) {missing[:8]}{'…' if len(missing) > 8 else ''} "
            f"in {d.relative_to(REPO)} — read from chapter 1")
    return parts, borrowed


class Ledger:
    """Folded deterministically from the seed and the per-gate deltas. Never summarised."""

    def __init__(self):
        self.items: dict[str, dict] = {}
        self.unmatched: list[str] = []

    def _new_id(self, kind: str, born: int) -> str:
        k = 1 + sum(1 for i in self.items if i.split(".")[0][1:] == str(born))
        return f"{LEDGER_KINDS[kind]}{born}.{k}"

    def add(self, kind: str, born: int, text: str, status: str | None = None,
            at: int | None = None) -> None:
        kind = kind.upper()
        iid = self._new_id(kind, born)
        self.items[iid] = {"kind": kind, "born": born, "text": text.strip(), "history": []}
        if status:
            self.items[iid]["history"].append((at or born, status.upper(), ""))

    def update(self, iid: str, status: str, text: str, at: int) -> None:
        iid = iid.upper()
        if iid not in self.items:
            self.unmatched.append(f"ch{at} ~ {iid} {status}: {text}")
            return
        self.items[iid]["history"].append((at, status.upper(), text.strip()))

    def apply(self, lines: str, at: int) -> None:
        for line in lines.splitlines():
            if m := UPDATE_RE.match(line):
                self.update(m.group(1), m.group(2), m.group(3), at)
            elif m := ADD_RE.match(line):
                self.add(m.group(1), at, m.group(2))

    def apply_seed(self, lines: str) -> None:
        for line in lines.splitlines():
            if m := SEED_RE.match(line):
                kind, born, status, at, text = m.groups()
                self.add(kind, int(born), text, status, int(at) if at else None)

    @staticmethod
    def settled(item: dict) -> bool:
        return any(s in SETTLED_STATUSES for _, s, _ in item["history"])

    def render(self) -> str:
        def line(iid, it):
            out = [f"[{iid}] {it['kind']}, since ch{it['born']}: {it['text']}"]
            out += [f"    ch{at} {s}" + (f": {t}" if t else "") for at, s, t in it["history"]]
            return "\n".join(out)
        open_ = [line(i, it) for i, it in self.items.items() if not self.settled(it)]
        done = [line(i, it) for i, it in self.items.items() if self.settled(it)]
        parts = ["Open:", *(open_ or ["(nothing yet)"])]
        if done:
            parts += ["", "Settled:", *done]
        return "\n".join(parts)


def seed_path(d: Path, k: int) -> Path:
    return d / f"ledger-seed-ch{k:03d}.md"


def ledger_for(d: Path, model_id: str, persona: str, n: int) -> tuple[Ledger, str]:
    """The ledger as of chapter n-1: the newest seed at or before n-1 whose later
    chapters are all v3 gates, then every v3 gate's deltas after it."""
    led, note = Ledger(), "no seed"
    seeds = sorted((int(p.stem[-3:]), p) for p in d.glob("ledger-seed-ch*.md"))
    k0 = 0
    for k, p in reversed(seeds):
        if k <= n - 1 and all(gate_path(d, i).exists() for i in range(k + 1, n)):
            _, lines = split_ledger(p.read_text(encoding="utf-8"))
            led.apply_seed(lines)
            k0, note = k, f"seed ch{k:03d}"
            break
    for i in range(k0 + 1, n):
        src = history_source(d, model_id, persona, i)
        if src is not None:
            _, lines = split_ledger(strip_header(src[0].read_text(encoding="utf-8")))
            led.apply(lines, i)
    return led, note


def seed_prompt(model_id: str, persona: str, k: int) -> str:
    d = v3_root(model_id) / persona
    parts = ["===== WHAT I SAID — your reactions, verbatim =====\n"]
    for i in range(1, k + 1):
        src = history_source(d, model_id, persona, i)
        if src is None:
            raise RuntimeError(f"no reaction on file for chapter {i} to seed the ledger from")
        body, _ = split_ledger(strip_header(src[0].read_text(encoding="utf-8")))
        title = checkpoint_bundle.display_title(slugs()[i - 1])
        parts.append(f"--- chapter {i}: {title} ---\n{body}\n")
    parts.append(f"Write your LEDGER as it stands after chapter {k}.")
    return "\n".join(parts)


def chat_prompt_v3(d: Path, model_id: str, persona: str, n: int, b: int,
                   items: list[tuple[int, str]], borrowed: list[int],
                   facts: str) -> tuple[str, str]:
    """--layout chat (2026-12-20): each decade as a conversation. Turn 1 carries the
    decade's fixed memory (fact record, earlier reactions, the LEDGER folded as of the
    boundary) and chapter B+1; each later chapter is a user turn after her own previous
    reply, verbatim. Call N's messages are call N-1's plus two turns, so an end-of-prompt
    cache (Bedrock) hits. Nothing after chapter N is seen. The per-call LEDGER is not
    re-rendered (it would break the prefix): she carries it in her replies."""
    import cold_read

    def ask(i: int) -> str:
        return "\n".join(x for x in (
            jacket_block(i), "===== THE NEW CHAPTER =====\n", chapter_block(i),
            f"Read chapter {i} and produce your REACTION, then your single gate block, "
            "then your LEDGER.") if x)

    first = []
    if b:
        body, _ = fact_checkpoint(b)
        first.append(f"===== WHAT HAPPENED (a record of the story through chapter {b}) "
                     f"=====\n\n{body}\n")
    early = "\n".join(p for i, p in items if i <= b)
    if early:
        first.append("===== WHAT I SAID (your own reactions, verbatim: everything for "
                     "this volume, the gate notes for earlier ones) =====\n\n" + early)
    led_b = None
    if b:
        led_b, _ = ledger_for(d, model_id, persona, b + 1)
        first.append(f"===== MY LEDGER (as of chapter {b}) =====\n\n{led_b.render()}\n")
    first.append(ask(b + 1))
    turns = ["\n".join(first)]
    for i in range(b + 1, n):
        said = strip_header(gate_path(d, i).read_text(encoding="utf-8")).strip()
        turns.append(cold_read.TURN_MARK.format(role="assistant") + said)
        turns.append(cold_read.TURN_MARK.format(role="user") + ask(i + 1))
    prompt = "".join(turns)
    hist = f"history ch001..ch{n - 1:03d}" if n > 1 else "history none"
    if borrowed:
        hist += f" (borrowed from {DONOR} {ranges(borrowed)})"
    lsha = hashlib.sha256((led_b.render() if led_b else "").encode()).hexdigest()[:12]
    prov = (f"memory {MEMORY}: facts {facts} · {hist} · ledger as of ch{b:03d} {lsha}"
            f" · layout chat" + (f" · route {ROUTE}" if ROUTE != "openrouter"
                                  and model_id.startswith("gemini") else ""))
    return prompt, prov


def read_prompt_v3(d: Path, model_id: str, persona: str, n: int) -> tuple[str, str]:
    """(prompt, memory provenance for the gate header)."""
    b = boundary(n)
    parts = [jacket_block(n)]
    if MEMORY == "full":
        if n > 1:
            parts.append(f"===== THE BOOK SO FAR (chapters 1–{n - 1}) =====\n")
            parts += [chapter_block(i) for i in range(1, n)]
        facts = f"raw ch001..ch{n - 1:03d}" if n > 1 else "none"
    else:
        facts = "none"
        if b:
            body, facts = fact_checkpoint(b)
            parts.append(f"===== WHAT HAPPENED (a record of the story through chapter {b}) "
                         f"=====\n\n{body}\n")
        if n - 1 > b:
            facts += f" + raw ch{b + 1:03d}..ch{n - 1:03d}"
    items, borrowed = history_items(d, model_id, persona, n) if n > 1 else ([], [])
    led, note = ledger_for(d, model_id, persona, n)
    if LAYOUT == "chat" and MEMORY != "full":
        return chat_prompt_v3(d, model_id, persona, n, b, items, borrowed, facts)
    if LAYOUT == "interleaved" and MEMORY != "full":
        # Append-only within a decade: everything up to the boundary first (fixed for
        # the whole decade), then each recent chapter followed by her reaction to it,
        # then the parts that change every call (LEDGER, the new chapter).
        early = "\n".join(p for i, p in items if i <= b)
        if early:
            parts.append("===== WHAT I SAID (your own reactions, verbatim: everything for "
                         "this volume, the gate notes for earlier ones) =====\n\n" + early)
        recent = {i: p for i, p in items if i > b}
        if n - 1 > b:
            parts.append("===== RECENT CHAPTERS (raw, still fresh), each followed by what "
                         "I said about it =====\n")
            for i in range(b + 1, n):
                parts.append(chapter_block(i))
                parts.append("===== WHAT I SAID about that chapter =====\n\n" + recent[i])
        # Everything above is the stable prefix the next call repeats: mark it for
        # providers that cache only at explicit breakpoints (stripped on other lanes).
        import cold_read
        parts.append(cold_read.CACHE_BREAK.strip("\n"))
        if n > 1:
            parts.append(f"===== MY LEDGER (as of chapter {n - 1}) =====\n\n{led.render()}\n")
    else:
        said = "\n".join(p for _, p in items)
        if said:
            parts.append("===== WHAT I SAID (your own reactions, verbatim: everything for "
                         "this volume, the gate notes for earlier ones) =====\n\n" + said)
        if n > 1:
            parts.append(f"===== MY LEDGER (as of chapter {n - 1}) =====\n\n{led.render()}\n")
        if MEMORY != "full" and n - 1 > b:
            parts.append("===== RECENT CHAPTERS (raw, still fresh) =====\n")
            parts += [chapter_block(i) for i in range(b + 1, n)]
    parts.append("===== THE NEW CHAPTER =====\n")
    parts.append(chapter_block(n))
    parts.append(f"Read chapter {n} and produce your REACTION, then your single gate "
                 "block, then your LEDGER.")
    prompt = "\n".join(parts)
    hist = f"history ch001..ch{n - 1:03d}" if n > 1 else "history none"
    if borrowed:
        hist += f" (borrowed from {DONOR} {ranges(borrowed)})"
    lsha = hashlib.sha256(led.render().encode()).hexdigest()[:12]
    prov = f"memory {MEMORY}: facts {facts} · {hist} · ledger {note} {lsha}"
    if LAYOUT != "blocked":
        prov += f" · layout {LAYOUT}"
    if ROUTE != "openrouter" and model_id.startswith("gemini"):
        prov += f" · route {ROUTE}"
    if led.unmatched:
        print(f"  ledger: {len(led.unmatched)} update(s) name an unknown id "
              f"(first: {led.unmatched[0]})", flush=True)
    return prompt, prov


def ensure_seed(model_id: str, persona: str, agent_fn, n: int) -> None:
    """A borrowed-history trial needs a ledger the chain gates never wrote: one call
    over her verbatim reactions (one hop from raw, never re-summarised after)."""
    d = v3_root(model_id) / persona
    k = n - 1
    while k > 0 and gate_path(d, k).exists():
        k -= 1
    if k == 0 or seed_path(d, k).exists():
        return
    sys_text, sha = sysprompt(persona, "core-ledger-seed.md")
    label = f"{model_id}·{persona}·ledger-seed-ch{k:02d}"
    raw = agent_fn(sys_text, seed_prompt(model_id, persona, k), label).strip()
    if not SEED_RE.search(raw.replace("\r", "")) and "LEDGER" not in raw.upper():
        raise RuntimeError(f"malformed ledger seed for {label} — {save_raw(d, k, label, raw)}")
    write_doc(seed_path(d, k), f"*{PROTOCOL_V3} · ledger seed ch{k:03d} · {model_id} · "
                               f"{persona} · prompt-sha {sha} · from borrowed chain reactions "
                               f"ch001..ch{k:03d} · {date.today().isoformat()}*", raw)
    print(f"  seed {label}", flush=True)


def clean_markdown(text: str) -> str:
    return "\n".join(line.rstrip() for line in text.strip().splitlines()) + "\n"


def save_raw(d: Path, n: int, label: str, raw: str, attempt: int = 1) -> str:
    """Preserve a rejected response so a failure is diagnosable.

    A gate is rejected when blank, too short, or missing a DECISION, CAPTURE
    or NEXT line (`gate_problem`), and retried once; the raw text used to be
    dropped on the floor — which costs a paid call and returns nothing to look
    at. The common causes leave distinct fingerprints: an empty body means the
    reasoning budget consumed `max_output_tokens` before any visible output, a
    body that stops mid-sentence means the same cap hit late, and a body that
    reads fine but lacks the heading means the model answered in its own
    format. They need different fixes, so keep the evidence.

    Written under `.failed/` (gitignored by the capture-panel rules) rather
    than beside the gates, so a rejected artifact can never be mistaken for a
    reader's actual reaction.
    """
    tag = "" if attempt == 1 else f"-try{attempt}"
    out = d / ".failed" / f"gate-ch{n:03d}-{date.today().isoformat()}{tag}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f"*REJECTED gate · {label} · {len(raw)} chars*\n\n{raw}\n",
                   encoding="utf-8")
    return f"{len(raw)} chars saved to {out.relative_to(REPO)}" if raw \
        else f"EMPTY response; marker at {out.relative_to(REPO)}"


# A gate shorter than this is not a reaction (the shortest real gate on file, a
# terse sonnet chain gate, is ~1.4k chars). The score lines catch truncation: a stream that
# drops mid-reaction (argon ch17, 2026-11-06) is long enough but never reaches them.
MIN_GATE_CHARS = 1000
MIN_MINT_CHARS = 800
SCORE_LINE_RE = {k: re.compile(rf"(?im)^\W*{k}\W*:\W*\S") for k in ("DECISION", "CAPTURE", "NEXT")}


def gate_problem(raw: str) -> str | None:
    """Why a gate response is unusable, or None. Blank, too short, or incomplete."""
    if not raw:
        return "blank"
    if len(raw) < MIN_GATE_CHARS:
        return f"too short ({len(raw)} chars < {MIN_GATE_CHARS})"
    missing = [k for k, rx in SCORE_LINE_RE.items() if not rx.search(raw)]
    if missing:
        return f"incomplete (no {'/'.join(missing)} line)"
    return None


# The v3 chapter frame's split fields (author 2026-12-29). Lanes whose history holds only
# old-format gates copy that format and drop them (deepseek and helium on the ch18 trial),
# so a v3 gate missing one is retried like a missing score line.
V3_FIELD_RE = {k: re.compile(rf"(?im)^\W*{k}\W*:\W*\S") for k in ("DRAG", "AGAIN", "PEAK")}


def gate_problem_v3(raw: str) -> str | None:
    """gate_problem, plus the v3 frame's DRAG, AGAIN and PEAK lines."""
    problem = gate_problem(raw)
    if problem:
        return problem
    missing = [k for k, rx in V3_FIELD_RE.items() if not rx.search(raw)]
    return f"incomplete (no {'/'.join(missing)} line)" if missing else None


def mint_problem(raw: str) -> str | None:
    if not raw:
        return "blank"
    if len(raw) < MIN_MINT_CHARS:
        return f"too short ({len(raw)} chars < {MIN_MINT_CHARS})"
    return None


_TRANSIENT = re.compile(r"Error code: (429|500|502|503|504)\b")
_TRANSIENT_WAITS = (15, 45, 120, 300)   # seconds; ~8 min in all before the lane gives up


def _transient_retry(agent_fn, system: str, prompt: str, label: str) -> str:
    """Provider-side transient errors (rate limit 429, overload 5xx) wait and retry
    the same call (2026-12-26: mistral's single endpoint returned 429 then 503 and
    ended the lane). Any other exception, or the last failure, propagates."""
    for wait in (*_TRANSIENT_WAITS, None):
        try:
            return agent_fn(system, prompt, label)
        except Exception as e:  # noqa: BLE001
            code = getattr(e, "status_code", None)
            if wait is None or not (code in (429, 500, 502, 503, 504) or _TRANSIENT.search(str(e))):
                raise
            print(f"  WAIT {label}: provider {code or str(e)[:40]} — retrying in {wait}s", flush=True)
            time.sleep(wait)


def call_with_retry(agent_fn, system: str, prompt: str, label: str,
                    check, d: Path, n: int, kind: str) -> str:
    """One call, and exactly one retry if `check` rejects it. A second rejection
    raises, which ends this reader's run: the lane never proceeds past a chapter
    it has no usable gate for (her later reactions would be read without it).
    Each rejected response is kept under .failed/ for diagnosis."""
    ask = prompt
    for attempt in (1, 2):
        raw = (_transient_retry(agent_fn, system, ask, label) or "").strip()
        problem = check(raw)
        if problem is None:
            if attempt == 2:
                print(f"  retry ok {label}", flush=True)
            return raw
        saved = save_raw(d, n, label, raw, attempt=attempt)
        if attempt == 1:
            print(f"  RETRY {label}: {kind} {problem} — {saved}", flush=True)
            # A reader whose history holds only old-format gates copies that format
            # (2026-12-29: minimax and deepseek dropped DRAG/AGAIN/PEAK twice on an
            # identical resend). Name what was missing on the retry.
            m = re.search(r"\(no ([A-Z/-]+) line\)", problem)
            if m:
                ask = (prompt + "\n\n(Your gate block must include every line of the "
                       f"format, including {m.group(1).replace('/', ', ')}; "
                       "\"none\" is a complete answer for any of them.)")
    raise RuntimeError(f"{kind} for {label} failed twice ({problem}) — {saved}")


def write_doc(path: Path, header: str, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"{header}\n\n{clean_markdown(body)}", encoding="utf-8")


def stop_chapter(stopped: Path) -> int | None:
    """The chapter a STOPPED marker records, or None if there is no marker.

    A stop ends the reader *after* that chapter. Chapters at or before it stay
    readable, so a revised chapter can be re-read with --fresh (author ruling
    2026-11-15); an unparseable marker blocks everything, as before."""
    if not stopped.exists():
        return None
    m = re.search(r"ch(\d+)", stopped.read_text())
    return int(m.group(1)) if m else 0


def note_stop(stopped: Path, model_id: str, persona: str, n: int) -> str:
    """Record a STOP at chapter n. An existing marker is the lane's record and is
    never moved by a re-read: a fresh STOP before it is reported, not written."""
    prior = stop_chapter(stopped)
    if prior is None:
        stopped.write_text(f"stopped at ch{n:03d}\n")
        print(f"  STOP {model_id}·{persona} at ch{n}", flush=True)
        return f"{model_id}·{persona}: STOPPED at ch{n}"
    if prior != n:
        print(f"  STOP {model_id}·{persona} at ch{n} on re-read; "
              f"recorded stop ch{prior:03d} kept", flush=True)
    return f"{model_id}·{persona}: STOPPED at ch{n}"


def run_reader(model_id: str, persona: str, agent_fn, to_n: int,
               fresh: int | None = None, start: int = 1) -> str:
    """Sequential chapters 1..to_n with decade mints. agent_fn(system, prompt, label).

    `fresh` names a single chapter whose existing gate (and decade mint, if it
    sits on a boundary) is overwritten instead of resumed past — the re-read of
    a revised chapter. Scoped to one chapter on purpose: the run's scope is the
    whole range 1..to_n, so a blanket refresh would re-read the entire book."""
    if MEMORY != "chain":
        return run_reader_v3(model_id, persona, agent_fn, to_n, fresh, start)
    d = dag_dir(model_id, persona)
    stopped = d / "STOPPED"
    read_frame, mint_frame = PERSONA_FRAMES.get(persona, ("core-chapter.md", "core-mint.md"))
    read_sys, read_sha = sysprompt(persona, read_frame)
    mint_sys, mint_sha = sysprompt(persona, mint_frame)
    if start > 1:
        b0 = boundary(start)
        if b0 and not ck_path(d, b0).exists():
            return (f"{model_id}·{persona}: --from {start} needs ck-ch{b0:03d} in {d} "
                    "(a diagnostic start borrows or pre-mints it; nothing was read)")
    for n in range(start, to_n + 1):
        halt = stop_chapter(stopped)
        if halt is not None and n > halt:
            return f"{model_id}·{persona}: stopped earlier (ch{halt:03d})"
        gp = gate_path(d, n)
        if not gp.exists() or n == fresh:
            label = f"{model_id}·{persona}·ch{n:02d}"
            raw = call_with_retry(agent_fn, read_sys, read_prompt(d, n), label,
                                  gate_problem, d, n, "gate")
            write_doc(gp, f"*{PROTOCOL} · gate ch{n:03d} · {model_id} · {persona} · "
                          f"prompt-sha {read_sha} · prose-sha {chapter_sha(n)}{variant_tag()} · "
                          f"{date.today().isoformat()}*", raw)
            print(f"  gate {label}", flush=True)
        if capture_gate.is_stop(capture_gate.parse_fields(gp.read_text())):
            return note_stop(stopped, model_id, persona, n)
        if n % DECADE == 0:
            cp = ck_path(d, n)
            if not cp.exists() or n == fresh:
                label = f"{model_id}·{persona}·mint-ch{n:02d}"
                raw = call_with_retry(agent_fn, mint_sys, mint_prompt(d, n), label,
                                      mint_problem, d, n, "mint")
                write_doc(cp, f"*{PROTOCOL} · carry-forward ck-ch{n:03d} · {model_id} · "
                              f"{persona} · prompt-sha {mint_sha}{variant_tag()} · "
                              f"{date.today().isoformat()}*", raw)
                print(f"  mint {label}", flush=True)
    return f"{model_id}·{persona}: through ch{to_n}"


def run_reader_v3(model_id: str, persona: str, agent_fn, to_n: int,
                  fresh: int | None = None, start: int = 1) -> str:
    """The v3 loop: no mints. A STOP still ends the reader."""
    if persona in PERSONA_FRAMES:
        raise RuntimeError(f"{persona} reads through its own frame; v3 memory is for capture readers")
    d = dag_dir(model_id, persona)
    stopped = d / "STOPPED"
    read_sys, read_sha = sysprompt(persona, "core-chapter-v3.md")
    for n in range(start, to_n + 1):
        halt = stop_chapter(stopped)
        if halt is not None and n > halt:
            return f"{model_id}·{persona}: stopped earlier (ch{halt:03d})"
        gp = gate_path(d, n)
        if not gp.exists() or n == fresh:
            if BORROW and n > 1:
                ensure_seed(model_id, persona, agent_fn, n)
            label = f"{lane_name(model_id)}·{persona}·ch{n:02d}·{MEMORY}"
            prompt, prov = read_prompt_v3(d, model_id, persona, n)
            raw = call_with_retry(agent_fn, read_sys, prompt, label,
                                  gate_problem_v3, d, n, "gate")
            if not LEDGER_HEAD_RE.search(raw):
                print(f"  note: {label} wrote no LEDGER", flush=True)
            write_doc(gp, f"*{PROTOCOL_V3}-{MEMORY} · gate ch{n:03d} · {lane_name(model_id)} · {persona} · "
                          f"prompt-sha {read_sha} · prose-sha {chapter_sha(n)}{variant_tag()} · "
                          f"{prov}" + (f" · {PROGRESS_ERA}" if progress_position(n) else "")
                          + f" · {date.today().isoformat()}*", raw)
            print(f"  gate {label} (~{len(prompt) // 4} tokens in)", flush=True)
        if is_volume_close(n) and (not vol_path(d, n).exists() or n == fresh):
            run_volume_ask(d, model_id, persona, agent_fn, n, read_sys, read_sha)
        if capture_gate.is_stop(capture_gate.parse_fields(gp.read_text())):
            return note_stop(stopped, model_id, persona, n)
    return f"{model_id}·{persona}: through ch{to_n}"


# model id -> OpenRouter provider model, read from ensemble-config.toml reader blocks.
OPENROUTER_MODELS = cold_read_config.openrouter_models()
OR_MAX_OUTPUT = 16000   # checkpoint mints run ~3.6k visible; the rest is reasoning headroom
OR_TIMEOUT = 900.0


def make_agent(model_id: str, effort: str):
    """Return (agent_fn(system,prompt,label), close())."""
    if model_id.startswith(authorship_audit.CLAUDE_PREFIX):
        def fn(system, prompt, label):
            import cold_read
            return authorship_audit.run_claude(model_id, system,
                                               cold_read.strip_cache_break(prompt), label)
        return fn, (lambda: None)
    import cold_read
    if ROUTE == "google" and model_id.startswith("gemini"):
        import json as _json
        lane = _json.loads((REPO / "audits" / "prices" / "baseline.json").read_text())["lanes"]
        pr = lane.get(model_id)
        prices = (pr["in"], pr["out"]) if pr else None
        holders = {}

        def fn(system, prompt, label):
            k = hashlib.sha256(system.encode()).hexdigest()[:8]
            if k not in holders:
                holders[k] = cold_read.make_google_agent_fn(
                    system_prompt=system, policy="capture", prices=prices,
                    effort=GOOGLE_THINKING)
            return (holders[k](prompt=prompt, model=model_id, label=label) or {}).get("output") or ""
        return fn, (lambda: None)
    if model_id in OPENROUTER_MODELS:
        import os
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise SystemExit("OPENROUTER_API_KEY not set in the environment.")
        selector = OPENROUTER_MODELS[model_id]
        holders = {}

        def fn(system, prompt, label):
            k = hashlib.sha256(system.encode()).hexdigest()[:8]
            if k not in holders:
                holders[k] = cold_read.make_openrouter_agent_fn(
                    system_prompt=system, policy="capture", effort=effort, api_key=key)
            r = holders[k](prompt=prompt, model=selector, label=label) or {}
            return r.get("output") or ""
        return fn, (lambda: None)
    # codex: developer_instructions fixed per thread factory -> make per-call factories
    holders = {}

    def fn(system, prompt, label):
        key = hashlib.sha256(system.encode()).hexdigest()[:8]
        if key not in holders:
            holders[key] = cold_read.make_codex_agent_fn(system_prompt=system, effort=effort)
        f, _ = holders[key]
        return (f(prompt=cold_read.strip_cache_break(prompt), model=model_id,
                  label=label) or {}).get("output") or ""

    def close():
        for _, c in holders.values():
            c()
    return fn, close


def assemble(model_id: str, persona: str) -> Path:
    d = dag_dir(model_id, persona)
    parts = []
    for n in range(1, len(slugs()) + 1):
        gp = gate_path(d, n)
        if gp.exists():
            parts.append(clean_markdown(gp.read_text(encoding="utf-8")).rstrip())
        if n % DECADE == 0 and ck_path(d, n).exists():
            parts.append(
                "\n----- CARRY-FORWARD MINTED AFTER CHAPTER "
                f"{n} -----\n"
                + clean_markdown(ck_path(d, n).read_text(encoding="utf-8")).rstrip()
            )
    out = PANEL_ROOT / lane_name(model_id) / f"{persona}--volume-dag.md"
    out.write_text(
        f"# Capture DAG record — {persona}\n\n*model: {model_id} · protocol: "
        f"{PROTOCOL} · assembled {date.today().isoformat()}*\n\n"
        + "\n".join(parts)
        + "\n",
        encoding="utf-8")
    return out


def resolve_lanes(models: list[str] | None, personas: list[str] | None,
                  named: list[str] | None, with_defaults: bool,
                  allow_retired: bool) -> list[tuple[str, str]]:
    """The (model, persona) pairs this run reads (author ruling 2026-11-21).

    The default lanes come from ensemble-config.toml [capture]. `--models` and
    `--personas` only NARROW them: a combination that lands outside the defaults is
    refused, so a run can never widen to an on-demand model or a second persona by
    listing what is on disk. Anything else is named in full with `--lane MODEL:PERSONA`.
    `--lane` alone runs only the named lanes; `--with-defaults` (or a narrowing
    `--models`/`--personas`) adds the defaults alongside them."""
    defaults = list(cold_read_config.capture_default_lanes())
    default_models = [m for m, _ in defaults]
    default_persona = cold_read_config.capture_default_persona()
    lanes: list[tuple[str, str]] = []
    if not named or models or personas or with_defaults:
        if cold_read_config.load_config()["capture"].get("default_lanes") is not None:
            # explicit default lanes (author ruling 2026-12-22): narrow by filtering
            want = [(m, p) for m, p in defaults
                    if (not models or m in models) and (not personas or p in personas)]
            asked = [(m, p) for m in (models or [None]) for p in (personas or [None])]
            outside = [(m or "*", p or "*") for m, p in asked
                       if not any((m is None or m == dm) and (p is None or p == dp)
                                  for dm, dp in defaults)]
        else:
            want = [(m, p) for m in (models or default_models)
                    for p in (personas or [default_persona])]
            outside = [(m, p) for m, p in want if (m, p) not in defaults]
        if outside:
            raise SystemExit(
                "not a default capture lane: " + ", ".join(f"{m}:{p}" for m, p in outside)
                + ". --models/--personas only narrow the defaults "
                + f"({', '.join(f'{m}:{p}' for m, p in defaults)}). Name any other lane "
                "in full, and only when the author named it for this run: "
                + " ".join(f"--lane {m}:{p}" for m, p in outside))
        lanes += want
    roster = set(cold_read_config.capture_models(include_available=True))
    retired_models = set(cold_read_config.capture_retired())
    for spec in named or []:
        m, sep, p = spec.partition(":")
        if not sep or not m or not p:
            raise SystemExit(f"--lane takes MODEL:PERSONA, got {spec!r}")
        if m not in roster and m not in retired_models:
            raise SystemExit(
                f"unknown capture model {m!r}. Add it to reviews/cold-read/ensemble-config.toml "
                "[capture] first — that file is the single roster for both instruments.")
        if m in retired_models and not allow_retired:
            raise SystemExit(
                f"refusing to run retired capture model {m} ([capture].retired). Pass "
                "--allow-retired if the author has named the model for this run.")
        if p in RETIRED_PERSONAS:
            raise SystemExit(
                f"refusing to run retired persona {p}. Retired by author ruling (see "
                "RETIRED_PERSONAS); her gates were erased 2026-09-26. Reviving one needs "
                "author approval.")
        if p not in ALL_PERSONAS:
            raise SystemExit(f"unknown persona {p!r}; known: {', '.join(ALL_PERSONAS)}")
        if (m, p) not in lanes:
            lanes.append((m, p))
    return lanes


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--models", nargs="+", default=None,
                    help="narrow the default lanes to these models (default: all of "
                         "[capture].models). Never adds a lane — use --lane")
    ap.add_argument("--personas", nargs="+", default=None, choices=ALL_PERSONAS,
                    help="narrow the default lanes to these personas (default: "
                         "[capture].default_persona). Never adds a lane — use --lane")
    ap.add_argument("--lane", nargs="+", action="extend", default=None, metavar="MODEL:PERSONA",
                    help="a non-default lane, named in full (an on-demand model, a second "
                         "persona, or both). Only when the author named it for this run. "
                         "Alone it runs only these lanes; add --with-defaults for both")
    ap.add_argument("--with-defaults", action="store_true",
                    help="with --lane: also run the default lanes")
    ap.add_argument("--no-html", action="store_true",
                    help="do not rebuild chronology.html after the run (default: rebuild "
                         "whenever a gate was written)")
    ap.add_argument("--paid-ok", action="store_true",
                    help="permit OpenRouter (paid) lanes: the author has authorized "
                         "paid reads for THIS run")
    ap.add_argument("--allow-retired", action="store_true",
                    help="with --lane: permit a model listed in [capture].retired "
                         "(an explicit author request)")
    ap.add_argument("--from", dest="start", type=int, default=1,
                    help="diagnostic: start the sequential read at this chapter instead of 1; "
                         "the lane must already hold the boundary checkpoint below it")
    ap.add_argument("--to", type=int, default=N_CH)
    ap.add_argument("--effort", default="low")
    ap.add_argument("--assemble", action="store_true")
    ap.add_argument("--fresh", action="store_true",
                    help="re-read the target chapter (--to N), overwriting its existing "
                         "gate and, on a decade boundary, re-minting its carry-forward")
    ap.add_argument("--check-stale", action="store_true",
                    help="report which existing gates were minted from prose that has "
                         "since changed, then exit. Costs no tokens.")
    ap.add_argument("--experiment", metavar="NAME",
                    help="write to reviews/capture-panel/split-experiments/NAME/ "
                         "instead of the real lanes (never read by capture_stats)")
    ap.add_argument("--dated", action="store_true",
                    help="experiments only: add chapter_dates lines (the real lanes are always dated)")
    ap.add_argument("--undated", action="store_true",
                    help="experiments only: read without date lines (the default for experiments)")
    ap.add_argument("--show-packet", type=int, metavar="N",
                    help="print chapter N as the reader would see it, then exit (no calls)")
    ap.add_argument("--memory", choices=["chain", "grounded", "full"],
                    default=str(cold_read_config.load_config()["capture"].get("memory", "chain")),
                    help="default [capture].memory. grounded = memory v3 "
                         "(grounded fact checkpoint + her verbatim reactions + ledger) in "
                         "dag/; full = v3 with the raw book in place of the checkpoint "
                         "(pre-pub reads), in dag-full/; chain = retired (refused)")
    ap.add_argument("--layout", choices=["blocked", "interleaved", "chat"],
                    default=str(cold_read_config.load_config()["capture"].get("layout", "blocked")),
                    help="v3 prompt order. interleaved = append-only per decade (each recent "
                         "chapter followed by her reaction; LEDGER and the new chapter last) so "
                         "provider prompt caches can bill the repeated prefix cheaply. Same "
                         "information as blocked. chat = each decade as a conversation (chapter, "
                         "her reply, next chapter…; LEDGER folded once per decade), for "
                         "end-of-prompt caches (Bedrock). Trials (2026-12-20): use with --experiment.")
    ap.add_argument("--route", choices=["openrouter", "google"],
                    default=str(cold_read_config.load_config()["capture"].get("gemini_route", "openrouter")),
                    help="gemini-* lanes only: google = call the Gemini API directly "
                         "(GEMINI_API_KEY), for its implicit prompt cache. Still a paid lane.")
    ap.add_argument("--google-thinking", choices=["minimal", "low", "medium", "high"],
                    help="--route google only: set the Gemini thinking level (default: the "
                         "model's own default, as tested 2026-12-20)")
    ap.add_argument("--borrow-history", action="store_true",
                    help="retired with the chain era (refused)")
    ap.add_argument("--borrow-from", metavar="DONOR",
                    help="new-model trial: with exactly one --lane MODEL:PERSONA, read as MODEL "
                         "into <MODEL>-on-<DONOR>/, taking chapters the lane has not read from "
                         "DONOR's own lane (same persona). SPEC 'Borrowed history'.")
    ap.add_argument("--show-prompt", type=int, metavar="N",
                    help="v3: print the assembled prompt for chapter N of the first "
                         "model/persona and its token estimate, then exit (no calls)")
    args = ap.parse_args()

    global EXPERIMENT, DATED, MEMORY, BORROW, DONOR, LAYOUT, ROUTE
    EXPERIMENT = args.experiment
    LAYOUT = args.layout
    ROUTE = args.route
    global GOOGLE_THINKING
    GOOGLE_THINKING = args.google_thinking
    MEMORY = args.memory
    BORROW = args.borrow_history
    if MEMORY == "chain" or BORROW:
        raise SystemExit("--memory chain and --borrow-history are retired: the chain-era "
                         "gates were removed at 3b27cd07 (in git at f1c719a5), and dag/ now "
                         "holds the v3 lanes")
    if not EXPERIMENT and args.undated:
        raise SystemExit("--undated requires --experiment: the real lanes read the book as it ships, dated")
    DATED = args.dated if EXPERIMENT else True
    lanes = resolve_lanes(args.models, args.personas, args.lane, args.with_defaults,
                          args.allow_retired)
    if args.borrow_from:
        if MEMORY == "chain":
            raise SystemExit("--borrow-from is for --memory grounded|full")
        if not args.lane or len(lanes) != 1 or args.with_defaults or args.models or args.personas:
            raise SystemExit("--borrow-from needs exactly one --lane MODEL:PERSONA and nothing else")
        (m0, p0), = lanes
        if args.borrow_from == m0:
            raise SystemExit("--borrow-from names the reader itself; drop it for a native read")
        DONOR = args.borrow_from
        if not donor_dir(p0).is_dir():
            raise SystemExit(f"no donor lane at {donor_dir(p0).relative_to(REPO)}")
    if args.show_packet:
        print(chapter_block(args.show_packet))
        return
    if args.show_prompt:
        if MEMORY == "chain":
            raise SystemExit("--show-prompt is for --memory grounded|full")
        m, p = lanes[0]
        prompt, prov = read_prompt_v3(dag_dir(m, p), m, p, args.show_prompt)
        print(prompt)
        print(f"\n[{prov} · ~{len(prompt) // 4} tokens]", file=sys.stderr)
        return

    if args.assemble:
        for m, p in lanes:
            print(assemble(m, p))
        return

    defaults = set(cold_read_config.capture_default_lanes())
    print("lanes:", flush=True)
    for m, p in lanes:
        kind = "default" if (m, p) in defaults else "named"
        cost = "PAID" if cold_read_config.is_openrouter(m) else "free"
        print(f"  {m + ':' + p:<40} {kind:<8} {cost}", flush=True)
    paid = [f"{m}:{p}" for m, p in lanes if cold_read_config.is_openrouter(m)]
    if paid and not args.paid_ok and not args.check_stale:
        raise SystemExit(
            f"refusing to start: {', '.join(paid)} bill OpenRouter per token. Pass "
            "--paid-ok only when the author has authorized paid reads for this run, or "
            "narrow with --models to the free lanes.")

    # Staleness is a warning, never a gate. A style edit to an early chapter must not
    # force a re-read of every downstream chapter; report the tiers and proceed.
    print_stale_report(stale_report(lanes, args.to))
    stale_facts = []
    if MEMORY == "grounded":
        for b in sorted({boundary(n) for n in range(max(args.start, 1), args.to + 1)} - {0}):
            p = (REPO / "reviews" / "cold-read" / "fact-consensus" / f"ck-ch{b:03d}.md"
                 if fact_model() == "consensus"
                 else cold_read_config.checkpoint_path(fact_model(), b))
            if p.exists() and fact_stale(b, p.read_text(encoding="utf-8")):
                import prose_scope
                ch = prose_scope.changed_since_file(slugs()[:b], p)
                verdict = prose_scope.summarize(ch)
                if ch and not any(prose_scope.affects_facts(a, b) for a in ch):
                    print(f"  facts ok: {p.relative_to(REPO)} — changes since are cosmetic, "
                          f"local or spent plants ({verdict})", flush=True)
                    continue
                stale_facts.append(p.name)
                print(f"  STALE FACTS: {p.relative_to(REPO)} predates a prose change in "
                      f"ch1..{b} — {verdict} (re-mint if a plant or revision adds a fact "
                      f"later chapters use)", flush=True)
    if args.check_stale:
        return

    results, failures = [], []

    def gate_stamps():
        return {g: g.stat().st_mtime for m, p in lanes
                for g in dag_dir(m, p).glob("gate-ch*.md")} if not EXPERIMENT else {}
    before = gate_stamps()

    def one(m, p):
        fn, close = make_agent(m, args.effort)
        try:
            results.append(run_reader(m, p, fn, args.to,
                                      args.to if args.fresh else None,
                                      start=args.start))
        except Exception as e:  # noqa: BLE001
            failures.append(f"{m}·{p}: {e}")
            print(f"  FAIL {m}·{p}: {e}", flush=True)
        finally:
            close()

    readers = lanes
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(lambda t: one(*t), readers))

    print("\n".join(results))
    if not args.no_html and not EXPERIMENT:
        after = gate_stamps()
        wrote = sum(1 for g, t in after.items() if before.get(g) != t)
        if wrote:
            import chronology_rebuild
            chronology_rebuild.rebuild(f"{wrote} new capture gate(s)")
    if stale_facts and not args.check_stale:
        # Repeated here because the start-of-run warning scrolls away under hundreds
        # of gate lines. Still a warning, never a gate (SPEC 'Checkpoint staleness').
        print(f"\nWARNING: these gates read STALE fact memory — {', '.join(stale_facts)} "
              "predate prose changes. Harmless after style edits; after a plot addition, "
              "re-mint the consensus checkpoints (tools/fact_consensus.py) and re-read.",
              flush=True)
    if args.fresh and MEMORY == "chain" and not EXPERIMENT:
        print(f"\nRe-read done. Before committing these gates, run "
              f"`tools/capture_delta.py --chapter {args.to}` (SPEC rule 3b) and report it.",
              flush=True)
    if failures:
        print("failures:")
        for f in failures:
            print(f"  {f}")
        sys.exit(1)


if __name__ == "__main__":
    main()
