#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex"]
# ///
"""Structural edit — blind diagnosis of a whole volume (or the series so far).

Stage 1, `diagnose`: a developmental-editor letter from raw prose plus the
public jacket, nothing else. No meta, no triage, no CLAUDE.md: Claude runs
through the clean headless lane (authorship_audit.run_claude), GPT through the
codex subscription lane in an empty cwd (cold_read.make_codex_agent_fn),
OpenRouter models only with the author's authorization (--paid).

Each letter has four parts (prompt: audits/structural/prompts/diagnose.md):
LETTER, CHAPTER MAP (per-chapter function + DRAG vote), FINDINGS (category,
chapters, severity, claim, evidence, question) and STRENGTHS. Quotes in the
evidence are checked against the bundle and marked; absence and pacing claims
carry no quote by nature and are checked later against
`tools/structure_metrics.py`, never trusted on one model's word.

A finding counts when two or more models report it (`consensus`, next stage):
two matchers (claude-opus-5-5, gpt-5.6-sol) judge every cross-editor pair of full
findings (prompts/match-pairs.md) and vote; groups are maximal cliques of agreed
pairs; a sign-off pass (prompts/match-signoff.md) writes each group's shared
statement and keeps only members that sign it with a verbatim quote. Scored against
audits/structural/gold/match-gold.toml by tools/structural_match_eval.py. The
meta-aware reconciliation that proposes changes comes after that.

  tools/structural_edit.py consensus --volume 1 [--rematch]
  tools/structural_edit.py consensus --volume 2 --letters-bundle <sha>   # older letters

Targets:
  --volume N             volume N alone, with its own jacket
  --volume N --through   volumes 1..N, judging volume N in the light of the
                         earlier ones (its chapter map covers volume N only)

Usage:
  tools/structural_edit.py diagnose --volume 1 --models gpt-5.6-sol claude-opus-5-5
  tools/structural_edit.py diagnose --volume 3 --through --models gpt-5.6-sol
  tools/structural_edit.py diagnose --volume 1 --dry-run     # sizes only, no calls
Unfinished volumes: planned chapters are absent unless
audits/structural/synopses/vol<N>.md gives an author-approved synopsis for them,
which is slotted in place and marked PLANNED (judged for placement and function,
never prose; quotes from it do not verify). Synopses change the bundle hash, so
`consensus` must be run with the same --no-synopses choice as `diagnose`.

Outputs: audits/structural/<target>/<model>.md (existing outputs are skipped
unless --fresh).

The bundle is the book as it ships: each chapter via
`checkpoint_bundle.reader_chapter_text` (clean prose plus the reader-facing date
lines), the same text the cold and capture readers see. `consensus` reads only
editor letters diagnosed from the current bundle; stale ones are skipped.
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
import checkpoint_bundle  # noqa: E402
import checkpoint_audit  # noqa: E402
import volume_scenes  # noqa: E402

ROOT = REPO / "audits" / "structural"
PROMPT = ROOT / "prompts" / "diagnose.md"
CLAUDE_PREFIX = "claude-"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


SYNOPSES = ROOT / "synopses"
# Planning vocabulary that must never reach a blind editor through a synopsis.
SYNOPSIS_BANNED = re.compile(
    r"\{\{|`|\bmeta-|\bre-?read|\bthesis\b|\bseeds?\b|\bseeded\b|\bundertow\b|"
    r"\bforeshadow|\bpays? off\b|\bpayoff\b|\bplant(?:s|ed)?\b|\bthread\b|\bruling\b|"
    r"\bdramatic irony\b|\breader\b", re.I)


def load_synopses(volume: int) -> dict[str, tuple[str, str]]:
    """slug -> (title, synopsis) from audits/structural/synopses/vol<N>.md.

    Format: one `## <slug>` section per planned (undrafted) chapter, its first line
    `Title: <display title>`, then the synopsis. Text before the first section and
    HTML comments are ignored. A synopsis states what happens on the page (who is
    there, what they do and say), never intent or design: anything matching
    SYNOPSIS_BANNED is refused, because these go to blind editors."""
    path = SYNOPSES / f"vol{volume}.md"
    if not path.exists():
        return {}
    raw = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)
    planned = set(volume_scenes.volume_slugs(volume, drafted_only=False))
    drafted = set(volume_scenes.volume_slugs(volume, drafted_only=True))
    out, errs = {}, []
    for m in re.finditer(r"^##\s+(\S+)\s*$(.*?)(?=^##\s|\Z)", raw, re.M | re.S):
        slug, body = m.group(1), m.group(2).strip()
        tm = re.match(r"Title:\s*(.+)", body)
        if slug not in planned:
            errs.append(f"{slug}: not a planned chapter of volume {volume}")
        elif slug in drafted:
            errs.append(f"{slug}: is drafted; its prose is used, remove the synopsis")
        elif not tm:
            errs.append(f"{slug}: first line must be 'Title: <display title>'")
        else:
            text = body[tm.end():].strip()
            bad = sorted({x.group(0) for x in SYNOPSIS_BANNED.finditer(tm.group(1) + " " + text)})
            if bad:
                errs.append(f"{slug}: planning vocabulary {bad}")
            elif not text:
                errs.append(f"{slug}: empty synopsis")
            else:
                out[slug] = (tm.group(1).strip(), text)
    if errs:
        raise SystemExit(f"{path.relative_to(REPO)}:\n  " + "\n  ".join(errs))
    return out


def bundle(volume: int, through: bool, synopses: bool = True) -> tuple[str, int, int, str]:
    """(text, first chapter no., last chapter no., prose-only text) of the volume under
    review. Planned chapters with an approved synopsis (audits/structural/synopses/
    vol<N>.md) are slotted in place, marked PLANNED, unless synopses=False; the
    prose-only text (no synopses) is what quotes are verified against."""
    slugs = checkpoint_bundle.reader_slugs()
    vols = range(1, volume + 1) if through else [volume]
    out, prose = [], []
    n_syn: dict[int, int] = {}
    for v in vols:
        _, packet = checkpoint_bundle.volume_packet(v)
        title = volume_scenes.volume_title(v)
        head = f"\n\n######## VOLUME {v}: {title} ########\n"
        out.append(head)
        prose.append(head)
        if packet:
            for part in ("===== JACKET / COVER COPY (marketing, not story) =====\n", packet):
                out.append(part)
                prose.append(part)
        syn = load_synopses(v) if synopses else {}
        drafted = set(volume_scenes.volume_slugs(v, drafted_only=True))
        last_n = None
        for s in volume_scenes.volume_slugs(v, drafted_only=False):
            if s in drafted:
                n = slugs.index(s) + 1
                last_n = n
                # The chapter as the book ships it, date lines included — the same text
                # the cold and capture readers see (checkpoint_bundle.reader_chapter_text).
                for part in (f"\n\n===== CHAPTER {n}: {checkpoint_bundle.display_title(s)} =====\n",
                             checkpoint_bundle.reader_chapter_text(s)):
                    out.append(part)
                    prose.append(part)
            elif s in syn:
                t, body = syn[s]
                where = f"after chapter {last_n}" if last_n else "at the start of the volume"
                out.append(f"\n\n===== PLANNED CHAPTER, not yet written ({where}): {t} "
                           f"— SYNOPSIS, not prose =====\n{body}\n")
                n_syn[v] = n_syn.get(v, 0) + 1
    own = volume_scenes.volume_slugs(volume, drafted_only=True)
    first, last = slugs.index(own[0]) + 1, slugs.index(own[-1]) + 1
    planned = len(volume_scenes.volume_slugs(volume, drafted_only=False))
    k = n_syn.get(volume, 0)
    absent = planned - len(own) - k
    note = ""
    if planned > len(own) and not k:
        # Wording unchanged from the pre-synopsis tool, so older letters keep their hash.
        note = (f"\nNote: volume {volume} is not finished; {planned - len(own)} of its "
                f"{planned} planned chapters are not written yet and are absent here. "
                "Judge what is present; do not count the gap itself as a finding.\n")
    elif planned > len(own):
        note = (f"\nNote: volume {volume} is not finished; {planned - len(own)} of its "
                f"{planned} planned chapters are not written yet. {k} of them "
                f"{'appears as a PLANNED CHAPTER synopsis' if k == 1 else 'appear as PLANNED CHAPTER synopses'}"
                ": the author's plan, not prose. Judge them for "
                "placement and structural function only, never for prose, length or "
                "texture; do not quote them as evidence; leave them out of the CHAPTER MAP.")
        if absent:
            note += (f" {absent} {'is' if absent == 1 else 'are'} absent entirely; judge what "
                     "is present and do not count the gap itself as a finding.")
        note += "\n"
    earlier = sum(n for v, n in n_syn.items() if v != volume)
    if earlier:
        note += (f"Note: {earlier} PLANNED CHAPTER synopses appear in earlier volumes; the same "
                 "rules apply to them.\n")
    return ("\n".join(out).strip() + "\n" + note, first, last,
            "\n".join(prose).strip() + "\n")


def user_prompt(volume: int, through: bool, text: str, first: int, last: int) -> str:
    scope = (f"volumes 1 to {volume}; review volume {volume} (chapters {first}-{last}) "
             "in the light of the earlier volumes, and raise series-level problems too"
             if through and volume > 1 else
             f"volume {volume} (chapters {first}-{last}), read on its own")
    return (f"Here is the text. Your review covers {scope}. The CHAPTER MAP covers "
            f"chapters {first}-{last} only.\n\n{text}")


def target_dir(volume: int, through: bool) -> Path:
    return ROOT / (f"vol1-{volume}" if through and volume > 1 else f"vol{volume}")


QUOTE = re.compile(r"[\"“]([^\"”\n|]{12,400})[\"”]")


def check_quotes(raw: str, page_norm: str) -> tuple[int, int, list[str]]:
    good, bad = 0, []
    for q in QUOTE.findall(raw):
        parts = [checkpoint_audit.words(x) for x in re.split(r"\.\.\.|…", q)]
        parts = [x for x in parts if x]
        if parts and all(x in page_norm for x in parts):
            good += 1
        else:
            bad.append(q)
    return good, good + len(bad), bad


def validate(raw: str, first: int, last: int) -> str:
    for part in ("LETTER", "CHAPTER MAP", "FINDINGS", "STRENGTHS"):
        if not re.search(rf"^\s*\**{part}\**\s*$", raw, re.M):
            raise RuntimeError(f"missing section {part}")
    mapped = {int(m) for m in re.findall(r"^\s*(\d+)\s*\|", raw, re.M)}
    missing = [n for n in range(first, last + 1) if n not in mapped]
    if len(missing) > max(2, (last - first + 1) // 10):
        raise RuntimeError(f"chapter map missing {len(missing)} chapters: {missing[:8]}")
    if len(re.findall(r"^\s*FINDING\s+\d+", raw, re.M)) < 1:
        raise RuntimeError("no findings")
    return raw.strip()


def run_model(model: str, system: str, user: str, label: str, effort: str) -> str:
    if model.startswith(CLAUDE_PREFIX):
        import authorship_audit
        return authorship_audit.run_claude(model, system, user, label)
    import cold_read
    if not model.startswith("gpt-"):
        # OpenRouter (paid): the reader block's provider_model, routed through the
        # shared adapter so the quantization floor and per-call cost line apply.
        import os
        import cold_read_config
        provider = cold_read_config.openrouter_models().get(model)
        if not provider:
            raise SystemExit(f"{model} has no provider_model in ensemble-config.toml")
        key = os.environ.get("OPENROUTER_API_KEY")
        if not key:
            raise RuntimeError("OpenRouter lane needs OPENROUTER_API_KEY (author-authorized)")
        print(f"[auth] openrouter lane {model} — billing PER TOKEN (author-authorized)",
              flush=True)
        fn = cold_read.make_openrouter_agent_fn(
            system_prompt=system, policy="structural", effort=effort, api_key=key)
        return fn(prompt=user, model=provider, label=label).get("output") or ""
    fn, close = cold_read.make_codex_agent_fn(system_prompt=system, effort=effort)
    try:
        return fn(prompt=user, model=model, label=label).get("output") or ""
    finally:
        close()


def diagnose(args) -> None:
    system = PROMPT.read_text(encoding="utf-8")
    text, first, last, prose = bundle(args.volume, args.through, not args.no_synopses)
    user = user_prompt(args.volume, args.through, text, first, last)
    # Quotes verify against the prose only: a quote from a synopsis is not evidence.
    page_norm = checkpoint_audit.words(prose)
    d = target_dir(args.volume, args.through)
    print(f"[structural] {d.relative_to(REPO)} · chapters {first}-{last} · "
          f"~{len(user) // 4:,} tokens in · bundle {sha(text)[:12]} · prompt {sha(system)[:12]}",
          flush=True)
    if args.dry_run:
        return
    for m in args.models:
        if not (m.startswith(CLAUDE_PREFIX) or m.startswith("gpt-")) and not args.paid:
            raise SystemExit(f"{m} is an OpenRouter (paid) lane; pass --paid only with "
                             "the author's authorization for this run")
    d.mkdir(parents=True, exist_ok=True)

    def one(m: str) -> str:
        out = d / f"{m}.md"
        if out.exists() and not args.fresh:
            return f"skip {m} (exists)"
        last_err = None
        # A paid lane gets one attempt: a retry re-bills the whole volume.
        for _ in range(2 if (m.startswith(CLAUDE_PREFIX) or m.startswith("gpt-")) else 1):
            t0 = time.time()
            try:
                raw = validate(run_model(m, system, user, f"structural-{d.name}-{m}",
                                         args.effort), first, last)
            except Exception as e:  # noqa: BLE001
                last_err = e
                print(f"  retry {m}: {e}", flush=True)
                continue
            good, total, bad = check_quotes(raw, page_norm)
            head = (f"*structural-diagnose-v1 · {d.name} · model {m} · chapters {first}-{last} · "
                    f"bundle {sha(text)[:12]} · prompt {sha(system)[:12]} · quotes verified "
                    f"{good}/{total} · {date.today().isoformat()}*\n\n")
            tail = ("" if not bad else "\n\n## Unverified quotes\n\n" +
                    "\n".join(f"- “{q}”" for q in bad) + "\n")
            out.write_text(head + raw + "\n" + tail, encoding="utf-8")
            return f"done {m}: quotes {good}/{total} · {time.time() - t0:.0f}s"
        return f"FAIL {m}: {last_err}"

    with ThreadPoolExecutor(max_workers=len(args.models)) as pool:
        for msg in pool.map(one, args.models):
            print(f"  {msg}", flush=True)


# --------------------------------------------------------------------- consensus
BLOCK = re.compile(r"^\s*(FINDING|STRENGTH)\s+(\d+)\s*$(.*?)(?=^\s*(?:FINDING|STRENGTH)\s+\d+\s*$|^\s*STRENGTHS\s*$|\Z)",
                   re.M | re.S)
FIELD = re.compile(r"^\s*([A-Z]+):\s*(.*?)(?=^\s*[A-Z]+:|\Z)", re.M | re.S)
MAPLINE = re.compile(r"^\s*(\d+)\s*\|\s*(.*?)\s*\|\s*DRAG:\s*(none|some|heavy)", re.M | re.I)


def parse_letter(path: Path) -> dict:
    raw = path.read_text(encoding="utf-8").split("\n\n## Unverified quotes")[0]
    items = {"F": [], "S": []}
    for kind, n, blob in BLOCK.findall(raw):
        f: dict = {k: " ".join(v.split()) for k, v in FIELD.findall(blob)}
        f["n"] = int(n)
        items["F" if kind == "FINDING" else "S"].append(f)
    drag = {int(n): d.lower() for n, _, d in MAPLINE.findall(raw)}
    fn = {int(n): fx.strip() for n, fx, _ in MAPLINE.findall(raw)}
    return {"items": items, "drag": drag, "function": fn}


def chapters_of(spec: str) -> set[int]:
    out = set()
    for a, b in re.findall(r"(\d+)\s*(?:[-–—]\s*(\d+))?", spec or ""):
        a = int(a)
        out |= set(range(a, int(b) + 1)) if b else {a}
    return out


# Matching (prompts/match-pairs.md, prompts/match-signoff.md). The matcher sees each
# finding in full (category, chapters, severity, CLAIM, EVIDENCE, QUESTION), never the
# claim alone, and judges PAIRS from different editors: same / part-of / related /
# different. Two matchers vote; a pair counts as the same complaint when both say
# `same`, or one says `same` and the other `part-of`. Groups are maximal cliques, never
# chains: every member of a group was judged the same complaint as every other member.
# A pair only one matcher called `same` is not dropped: it joins the cliques as a
# candidate edge and goes to the sign-off, where one model writes the shared statement
# and each member signs only with a verbatim quote from its own claim or evidence,
# checked here by code. Members that do not sign are listed as related, not counted.
LABEL = r"[A-Z]S?\d+"
PAIR_LINE = re.compile(rf"^[\s`*\-]*({LABEL})\s*[,–—-]?\s*({LABEL})\s+(same|part-of|related|different)"
                       rf"(?:\s*\(?\s*({LABEL})\s*([<>])\s*({LABEL})\s*\)?)?\s*(?:\|\s*(.*?))?[`\s]*$",
                       re.M | re.I)
SIGN_LINE = re.compile(rf"^[\s`*\-]*({LABEL})\s*:?\s+SIGNS\s*:?\s+(yes|no)\b\s*\|?\s*(.*?)\s*$",
                       re.M | re.I)
SHARED_LINE = re.compile(r"^[\s`*]*SHARED:\s*\**\s*(.+?)\s*\**\s*$", re.M)
DEFAULT_MATCHERS = ["claude-opus-5-5", "gpt-5.6-sol"]
SIGNOFF_MODEL = "claude-opus-5-5"
CHUNK_ITEMS = 70          # above this many items of one kind, match editor pair by editor pair
LABELS = ("same", "part-of", "related", "different")
SEV_RANK = {"major": 0, "moderate": 1, "minor": 2}


def sev_of(f: dict) -> str:
    return (f.get("SEVERITY", "?").split() or ["?"])[0].strip(".,;—-").lower()


def is_letter(p: Path) -> bool:
    # Skips consensus/reconcile outputs, non-letter notes, and macOS "._" sidecar files.
    if p.name.startswith("."):
        return False
    return p.read_bytes()[:40].startswith(b"*structural-diagnose")


def load_letters(d: Path, bundle_sha: str) -> dict:
    """Editor letters in `d` diagnosed from `bundle_sha`, shuffled into letters A, B, …
    deterministically (sha of model name + bundle), so no model is always Editor A."""
    paths, skipped = [], []
    for p in sorted(d.glob("*.md")):
        if not is_letter(p):          # consensus, reconcile, and any non-letter notes
            continue
        m = re.search(r"bundle ([0-9a-f]{12})", p.read_text(encoding="utf-8").split("\n", 1)[0])
        if m and m.group(1) != bundle_sha:
            skipped.append((p.name, m.group(1)))
            continue
        paths.append(p)
    parsed = {p.stem: parse_letter(p) for p in paths}
    order = sorted(parsed, key=lambda m: sha(m + bundle_sha))
    letter = {m: chr(ord("A") + i) for i, m in enumerate(order)}
    by_label = {}
    for m in order:
        for f in parsed[m]["items"]["F"]:
            by_label[f"{letter[m]}{f['n']}"] = (m, f, "F")
        for f in parsed[m]["items"]["S"]:
            by_label[f"{letter[m]}S{f['n']}"] = (m, f, "S")
    return {"models": order, "parsed": parsed, "letter": letter, "by_label": by_label,
            "bundle": bundle_sha, "skipped": skipped}


def label_key(x: str) -> tuple:
    return (x[0], "S" in x[1:], int(re.sub(r"\D", "", x)))


def item_block(label: str, f: dict, kind: str) -> str:
    head = (f"{label} · strength" if kind == "S" else f"{label} · {f.get('CATEGORY', '')}")
    head += f" · ch {f.get('CHAPTERS', '')}"
    if kind == "F":
        head += f" · severity {sev_of(f)}"
    out = [head, f"CLAIM: {f.get('CLAIM', '')}", f"EVIDENCE: {f.get('EVIDENCE', '')}"]
    if f.get("QUESTION"):
        out.append(f"QUESTION: {f['QUESTION']}")
    return "\n".join(out)


class MatchCache:
    """Raw model outputs keyed by sha(model + prompt + input), one JSON file per scope."""

    def __init__(self, path: Path):
        import json
        import threading
        self.path, self._json, self._lock = path, json, threading.Lock()
        self.data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}

    def call(self, model: str, system: str, user: str, label: str, effort: str,
             rematch: bool, tag: str) -> str:
        key = sha(model + "\n" + system + "\n" + user)[:16]
        if not rematch and key in self.data:
            return self.data[key]["raw"]
        last = None
        for _ in range(2):
            try:
                raw = run_model(model, system, user, label, effort)
                if raw.strip():
                    break
                last = RuntimeError("empty output")
            except Exception as e:  # noqa: BLE001
                last = e
                print(f"  retry {tag} {model}: {e}", file=sys.stderr, flush=True)
        else:
            raise RuntimeError(f"{tag} {model} failed: {last}")
        with self._lock:
            self.data[key] = {"model": model, "tag": tag, "date": date.today().isoformat(),
                              "raw": raw}
            self.path.write_text(self._json.dumps(self.data, indent=1, ensure_ascii=False),
                                 encoding="utf-8")
        return raw


def parse_pairs(raw: str, L: dict, allowed: set[str]) -> dict:
    """{frozenset(pair): (label, narrower-or-None, reason)}; first line for a pair wins."""
    out = {}
    bl = L["by_label"]
    for x, y, lab, n1, op, n2, reason in PAIR_LINE.findall(raw):
        lab = lab.lower()
        if x not in allowed or y not in allowed or x == y:
            continue
        if bl[x][0] == bl[y][0] or bl[x][2] != bl[y][2]:
            continue
        key = frozenset((x, y))
        if key in out:
            continue
        narrower = None
        if lab == "part-of" and n1 and n2:
            narrower = n1 if op == "<" else n2
            if narrower not in key:
                narrower = None
        out[key] = (lab, narrower, (reason or "").strip())
    return out


def pairwise(L: dict, matchers: list[str], cache: MatchCache, rematch: bool, effort: str,
             jobs: int, scope: str) -> tuple[dict, dict]:
    """Run every matcher over every kind (findings, strengths). Returns
    ({matcher: {pair: judgment}}, {matcher: raw text})."""
    from itertools import combinations
    system = (ROOT / "prompts" / "match-pairs.md").read_text(encoding="utf-8")
    bl = L["by_label"]
    tasks = []
    for kind in ("F", "S"):
        labs = sorted((x for x, v in bl.items() if v[2] == kind), key=label_key)
        eds = sorted({x[0] for x in labs})
        if len(eds) < 2:
            continue
        chunks = [eds] if len(labs) <= CHUNK_ITEMS else [list(c) for c in combinations(eds, 2)]
        for ch in chunks:
            mine = [x for x in labs if x[0] in ch]
            user = (f"Editors: {', '.join(ch)}. Items: "
                    f"{'findings' if kind == 'F' else 'strengths'}.\n\n" +
                    "\n\n".join(item_block(x, bl[x][1], kind) for x in mine))
            for m in matchers:
                tasks.append((m, kind, tuple(ch), set(mine), user))

    def one(t):
        m, kind, ch, _, user = t
        tag = f"pairs-{kind}-{''.join(ch)}"
        raw = cache.call(m, system, user, f"structural-pairs-{scope}-{kind}", effort, rematch, tag)
        return t, raw

    judg = {m: {} for m in matchers}
    raws = {m: [] for m in matchers}
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        for (m, kind, ch, mine, _), raw in pool.map(one, tasks):
            for k, v in parse_pairs(raw, L, mine).items():
                judg[m].setdefault(k, v)
            raws[m].append(f"#chunk {kind} {''.join(ch)}\n{raw.strip()}\n")
    return judg, raws


def vote(judg: dict, matchers: list[str]) -> tuple[set, set, dict]:
    """counted: every matcher says same or part-of and at least one says same (with
    two matchers: same+same or same+part-of; with one: same). candidate: at least one
    matcher says same but the pair is not counted, or every matcher says part-of with
    the same finding narrower. Candidates go to the sign-off, never straight into the
    count. detail: {pair: {matcher: judgment}}."""
    detail: dict = {}
    for m in matchers:
        for k, v in judg[m].items():
            detail.setdefault(k, {})[m] = v
    counted, candidate = set(), set()
    for k, per in detail.items():
        js = [per.get(m, ("different", None, "")) for m in matchers]
        labs = [j[0] for j in js]
        if "same" in labs and all(x in ("same", "part-of") for x in labs):
            counted.add(k)
        elif "same" in labs:
            candidate.add(k)
        elif (len(matchers) > 1 and all(x == "part-of" for x in labs)
              and len({j[1] for j in js}) == 1 and js[0][1]):
            # Every matcher agrees one finding is a narrower case of the other (a broad
            # finding that makes several complaints, one of which is the narrow one's).
            # Not counted, but put to the sign-off: the broader editor is counted only
            # if the narrow complaint is the central point of its own claim.
            candidate.add(k)
    return counted, candidate, detail


def maximal_cliques(adj: dict) -> list[frozenset]:
    out = []

    def bk(r, p, x):
        if not p and not x:
            out.append(frozenset(r))
            return
        pivot = max(p | x, key=lambda u: len(adj[u] & p))
        for v in list(p - adj[pivot]):
            bk(r | {v}, p & adj[v], x & adj[v])
            p = p - {v}
            x = x | {v}
    bk(set(), set(adj), set())
    return out


def candidate_groups(counted: set, candidate: set, log: list) -> list[frozenset]:
    """Maximal cliques on counted + candidate edges. Edges join findings of different
    editors only, so a clique holds at most one finding per editor by construction.
    When two cliques differ only in which finding ONE editor contributes (that editor
    wrote two findings that each match the same others), only the more central one is
    kept: more counted edges inside the clique, then more counted edges overall, then
    the editor's earlier finding (letters list findings most important first). The
    other finding is still listed under the group as related."""
    adj: dict = {}
    for k in counted | candidate:
        a, b = tuple(k)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    deg = {}
    for k in counted:
        for x in k:
            deg[x] = deg.get(x, 0) + 1
    cl = [c for c in maximal_cliques(adj) if len(c) >= 2]

    def inside(c):
        return sum(1 for a in c for b in c if a < b and frozenset((a, b)) in counted)
    cl.sort(key=lambda c: (-len(c), -inside(c), -sum(deg.get(x, 0) for x in c),
                           sorted(label_key(x) for x in c)))
    kept = []
    for c in cl:
        twin = next((k for k in kept if len(k) == len(c) and len(k & c) == len(c) - 1
                     and {x[0] for x in k} == {x[0] for x in c}), None)
        if twin:
            log.append(f"alternate clique {' '.join(sorted(c, key=label_key))} not kept: "
                       f"{' '.join(sorted(c - twin))} is the same editor's less central "
                       f"finding than {' '.join(sorted(twin - c))} in "
                       f"{' '.join(sorted(twin, key=label_key))}")
            continue
        kept.append(c)
    return kept


def _norm(t: str) -> str:
    t = t.translate(str.maketrans({"“": '"', "”": '"', "‘": "'", "’": "'", "–": "-", "—": "-"}))
    return " ".join(t.split())


def verify_quote(q: str, f: dict) -> bool:
    """Exact substring of the member's CLAIM or EVIDENCE after whitespace (and curly
    quote / dash) normalization; at least four words; outer quote marks and one
    trailing punctuation mark are ignored."""
    q = q.strip().strip("\"“”'‘’").strip()
    if len(q.split()) < 4 or "..." in q or "…" in q:
        return False
    for cand in (q, q.rstrip(".,;:")):
        n = _norm(cand)
        if any(n in _norm(f.get(fld, "")) for fld in ("CLAIM", "EVIDENCE")):
            return True
    return False


def sign_off(groups: list, L: dict, model: str, cache: MatchCache, rematch: bool,
             jobs: int, scope: str) -> list[dict]:
    """One sign-off call per proposed group (an iterable of labels). Returns, per group,
    the shared statement, the members that signed it with a code-verified verbatim
    quote, and the members that did not."""
    system = (ROOT / "prompts" / "match-signoff.md").read_text(encoding="utf-8")
    bl = L["by_label"]

    def one(g):
        mem = sorted(g, key=label_key)
        kind = bl[mem[0]][2]
        user = ("Proposed members (" + ("strengths" if kind == "S" else "findings") + "):\n\n"
                + "\n\n".join(item_block(x, bl[x][1], kind) for x in mem))
        raw, sh = "", None
        for attempt in range(2):
            raw = cache.call(model, system, user, f"structural-signoff-{scope}", "medium",
                             rematch or attempt > 0, "signoff-" + "-".join(mem))
            sh = SHARED_LINE.search(raw)
            if sh:
                break
        r: dict = {"members": mem, "kind": kind, "shared": "", "signers": [],
                   "nonsigners": [], "raw": raw}
        if sh is None:
            r["error"] = "sign-off output had no SHARED line"
            r["nonsigners"] = [(x, "sign-off unparseable") for x in mem]
            return r
        r["shared"] = sh.group(1).strip().strip("`")
        said = {}
        for x, yn, rest in SIGN_LINE.findall(raw):
            if x in mem and x not in said:
                said[x] = (yn.lower(), rest.strip())
        for x in mem:
            yn, rest = said.get(x, ("no", "no SIGNS line"))
            if yn == "yes" and verify_quote(rest, bl[x][1]):
                r["signers"].append((x, rest.strip().strip("\"“”").strip()))
            elif yn == "yes":
                r["nonsigners"].append((x, f"quote not found verbatim in its claim/evidence: {rest[:160]}"))
            else:
                r["nonsigners"].append((x, rest or "did not sign"))
        return r

    with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
        return list(pool.map(one, groups))


def signers_of(r: dict) -> frozenset:
    return frozenset(x for x, _ in r["signers"])


def group_key(r: dict) -> list:
    return sorted((label_key(x) for x in signers_of(r)))


def merge_overlaps(final: list[dict], L: dict, model: str, cache: MatchCache, rematch: bool,
                   jobs: int, scope: str, log: list) -> list[dict]:
    """Merge sign-off (author ruling 2026-12-14). When two or more signed groups share a
    member, one sign-off runs on the union of their signers. If every member of the union
    signs a single shared statement (same rules: main complaint, verbatim quote verified
    by code), the merged group replaces them; otherwise they stay separate and are marked
    as overlapping in consensus.md. Never merged by chaining: a union is proposed only
    from the groups that share one member, and only an all-sign result merges. Repeats
    until no untried union is left; proposals are made and applied in label order."""
    tried: set = set()
    rnd = 0
    while True:
        rnd += 1
        by_member: dict = {}
        for r in final:
            for x in signers_of(r):
                by_member.setdefault(x, []).append(r)
        props: dict = {}
        for x in sorted(by_member, key=label_key):
            gs = by_member[x]
            if len(gs) < 2:
                continue
            union = frozenset().union(*(signers_of(r) for r in gs))
            if union in tried or union in props:
                continue
            props[union] = (x, gs)
        if not props:
            return final
        order = sorted(props, key=lambda u: sorted(label_key(x) for x in u))
        tried |= set(order)
        results = sign_off(order, L, model, cache, rematch, jobs, scope)
        for u, res in zip(order, results):
            x, gs = props[u]
            names = "; ".join(" ".join(sorted(signers_of(r), key=label_key)) for r in gs)
            mem = " ".join(sorted(u, key=label_key))
            if res.get("error") or len(res["signers"]) != len(u):
                why = res.get("error") or "; ".join(f"{y}: {w}" for y, w in res["nonsigners"])
                log.append(f"merge sign-off round {rnd} (groups {names}, sharing {x}): "
                           f"union {mem} not merged — “{res['shared']}” — {why}")
                continue
            if any(r not in final for r in gs):
                log.append(f"merge sign-off round {rnd} (groups {names}, sharing {x}): "
                           f"union {mem} signed but a source group was already merged this "
                           f"round; deferred")
                tried.discard(u)
                continue
            for r in gs:
                final.remove(r)
            final.append(res)
            log.append(f"merge sign-off round {rnd}: groups {names} (sharing {x}) merged — "
                       f"every member of {mem} signs “{res['shared']}”")
        final.sort(key=group_key)


def match_pipeline(L: dict, d: Path, matchers: list[str], signoff_model: str,
                   rematch: bool = False, effort: str = "medium", jobs: int = 6,
                   signoff: bool = True) -> dict:
    cache = MatchCache(d / "consensus.cache.json")
    judg, raws = pairwise(L, matchers, cache, rematch, effort, jobs, d.name)
    for m in matchers:
        (d / f"consensus.pairs.{m}.txt").write_text("\n".join(raws[m]), encoding="utf-8")
    counted, candidate, detail = vote(judg, matchers)
    log: list[str] = []
    groups = candidate_groups(counted, candidate, log)
    res = {"judg": judg, "counted": counted, "candidate": candidate, "detail": detail,
           "cliques": groups, "log": log, "final": [], "dropped": []}
    if not signoff:
        return res
    signed = sign_off(groups, L, signoff_model, cache, rematch, jobs, d.name)
    bl = L["by_label"]
    alive = []
    for r in signed:
        eds = {bl[x][0] for x, _ in r["signers"]}
        (alive if len(eds) >= 2 else res["dropped"]).append(r)
    # A group whose signers are a subset of another surviving group's is the same
    # finding seen through a smaller clique: keep the larger, log the smaller.
    alive.sort(key=lambda r: (-len(r["signers"]), group_key(r)))
    for r in alive:
        s = signers_of(r)
        big = next((k for k in res["final"] if s <= signers_of(k)), None)
        if big:
            log.append(f"group {' '.join(r['members'])} dropped after sign-off: its signers "
                       f"{' '.join(sorted(s, key=label_key))} all sign the larger group "
                       f"“{big['shared']}”")
        else:
            res["final"].append(r)
    res["final"] = merge_overlaps(sorted(res["final"], key=group_key), L, signoff_model,
                                  cache, rematch, jobs, d.name, log)
    return res


def consensus(args) -> None:
    d = target_dir(args.volume, args.through)
    # Editor letters only (never consensus, reconcile or other notes), and only those
    # diagnosed from the current bundle: a letter on an older text is stale and is left
    # out rather than mixed in. --letters-bundle names an older bundle explicitly.
    current = sha(bundle(args.volume, args.through, not args.no_synopses)[0])[:12]
    use = current
    if args.letters_bundle:
        use = args.letters_bundle[:12]
        print(f"using letters from bundle {use} (current {current})", file=sys.stderr)
    L = load_letters(d, use)
    for name, b in L["skipped"]:
        print(f"skip {name}: diagnosed from bundle {b}, using {use} "
              "(re-run diagnose --fresh to include it)", file=sys.stderr)
    if len(L["models"]) < 2:
        raise SystemExit(f"need two or more letters in {d.relative_to(REPO)}")
    matchers = [args.matcher] if args.matcher else args.matchers
    for m in matchers + [args.signoff_model]:
        if not (m.startswith(CLAUDE_PREFIX) or m.startswith("gpt-")):
            raise SystemExit(f"{m} is not a subscription lane; matchers run claude-* or gpt-* only")
    t0 = time.time()
    res = match_pipeline(L, d, matchers, args.signoff_model, args.rematch, args.effort,
                         args.jobs)
    write_consensus(d, L, res, matchers, args.signoff_model, use, current)
    print(f"wrote {(d / 'consensus.md').relative_to(REPO)}: "
          f"{sum(1 for r in res['final'] if r['kind'] == 'F')} shared findings, "
          f"{sum(1 for r in res['final'] if r['kind'] == 'S')} shared strengths · "
          f"{len(res['counted'])} counted pairs, {len(res['candidate'])} candidate pairs, "
          f"{len(res['cliques'])} groups to sign-off, {len(res['dropped'])} dropped · "
          f"{time.time() - t0:.0f}s")


def write_consensus(d: Path, L: dict, res: dict, matchers: list[str], signoff_model: str,
                    use: str, current: str) -> None:
    bl, letter, models = L["by_label"], L["letter"], L["models"]
    short = {m: m.split("-")[1] if m.startswith("claude-") else m.split("-")[-1]
             for m in matchers}

    def votes(a, b):
        per = res["detail"].get(frozenset((a, b)), {})
        out = []
        for m in matchers:
            lab, nar, _ = per.get(m, ("different", None, ""))
            out.append(lab + (f" ({nar} narrower)" if nar else ""))
        return "/".join(out)

    def g_rank(r):
        sv = min((SEV_RANK.get(sev_of(bl[x][1]), 2) for x, _ in r["signers"]), default=2)
        return (-len(r["signers"]), sv)
    final = sorted(res["final"], key=g_rank)
    groups_of: dict = {}
    for i, r in enumerate([r for r in final if r["kind"] == "F"], 1):
        r["id"] = f"C{i}"
        for x, _ in r["signers"]:
            groups_of.setdefault(x, []).append(r["id"])
    for i, r in enumerate([r for r in final if r["kind"] == "S"], 1):
        r["id"] = f"CS{i}"

    def overlaps(r) -> str:
        # Groups that share a signer but did not merge at the merge sign-off.
        out = []
        for o in final:
            if o is r or o["kind"] != r["kind"]:
                continue
            sh = sorted(signers_of(r) & signers_of(o), key=label_key)
            if sh:
                out.append(f"overlaps {o['id']} (shares {', '.join(sh)})")
        return "; ".join(out)

    def related(r) -> list[str]:
        sig = {x for x, _ in r["signers"]}
        lines = []
        for x, why in r["nonsigners"]:
            m, f, _ = bl[x]
            lines.append(f"  - **{x}** ({m}; ch {f.get('CHAPTERS', '')}): {f.get('CLAIM', '')} "
                         f"*Proposed, did not sign: {why}*")
        seen = sig | {x for x, _ in r["nonsigners"]}
        extra = {}
        for k, per in res["detail"].items():
            if not (k & sig):
                continue
            (z,) = tuple(k - sig) if len(k - sig) == 1 else (None,)
            if z is None or z in seen:
                continue
            (s,) = tuple(k & sig)
            if all(v[0] == "different" for v in per.values()):
                continue
            extra.setdefault(z, []).append(f"{s}: {votes(s, z)}")
        for z in sorted(extra, key=label_key):
            m, f, _ = bl[z]
            also = f" (in {', '.join(groups_of[z])})" if z in groups_of else ""
            lines.append(f"  - **{z}** ({m}; ch {f.get('CHAPTERS', '')}){also}: {f.get('CLAIM', '')} "
                         f"*Matchers vs {'; '.join(extra[z])}*")
        return lines

    vote_rule = ("a pair counts when both matchers call it the same complaint, or one says "
                 "same and the other part-of" if len(matchers) > 1 else
                 "a pair counts when the matcher calls it the same complaint")
    bundle_note = (f"letters diagnosed from bundle {use} (current text bundle {current})"
                   if use != current else f"letters diagnosed from the current bundle {use}")
    out = [f"# Structural consensus — {d.name}", "",
           f"*Letters: {', '.join(f'{letter[m]} = {m}' for m in models)} (order shuffled per "
           f"bundle; no model is fixed as A); {bundle_note}. Matchers: "
           f"{', '.join(matchers)}, judging pairs of findings from different editors on the "
           f"full finding (claim, evidence, question); {vote_rule}. Groups are maximal "
           f"cliques (every member judged the same complaint as every other), never chains; "
           f"a pair only one matcher called the same, or both called part-of in the same "
           f"direction, is put to the sign-off rather than dropped. Sign-off ({signoff_model}): the heading is a neutral statement of the "
           f"shared complaint, and an editor is counted only if its finding signs it with a "
           f"verbatim quote from its own claim or evidence, checked by code. Signed groups "
           f"that share a member get one more sign-off on their union: they merge only if "
           f"every member signs one shared statement, else they stay separate, marked "
           f"\"overlaps\". Votes are shown "
           f"as {'/'.join(short[m] for m in matchers)}. Single-editor findings are in the "
           f"letters, not here. {date.today().isoformat()}.*", ""]
    out += ["## Findings raised by two or more editors", ""]
    for r in [r for r in final if r["kind"] == "F"]:
        sig = [x for x, _ in r["signers"]]
        eds = sorted({bl[x][0] for x in sig}, key=lambda e: letter[e])
        chs = sorted(set().union(*(chapters_of(bl[x][1].get("CHAPTERS", "")) for x in sig)))
        sev = "/".join(sorted({sev_of(bl[x][1]) for x in sig}, key=lambda v: SEV_RANK.get(v, 3)))
        pairs = [f"{a}–{b} {votes(a, b)}" for i, a in enumerate(sig) for b in sig[i + 1:]]
        out.append(f"### {r['id']}. {r['shared']}")
        out.append(f"*{len(eds)} editors name this ({', '.join(letter[e] + ' ' + e for e in eds)}) · "
                   f"severity {sev} · chapters "
                   f"{', '.join(map(str, chs)) if len(chs) < 25 else f'{chs[0]}–{chs[-1]}'} · "
                   f"votes: {'; '.join(pairs)}"
                   f"{' · ' + overlaps(r) if overlaps(r) else ''}*")
        out.append("")
        for x, q in r["signers"]:
            m, f, _ = bl[x]
            also = [g for g in groups_of.get(x, []) if g != r["id"]]
            out.append(f"- **{x}** ({m}, {f.get('CATEGORY', '')}; ch {f.get('CHAPTERS', '')})"
                       f"{' (also in ' + ', '.join(also) + ')' if also else ''}: {f.get('CLAIM', '')}  ")
            out.append(f"  Evidence: {f.get('EVIDENCE', '')}  ")
            out.append(f"  Question: {f.get('QUESTION', '')}  ")
            out.append(f"  Signs with: “{q}”")
        rel = related(r)
        if rel:
            out += ["", "  Related, not counted:"] + rel
        out.append("")
    out += ["## Strengths named by two or more editors", ""]
    for r in [r for r in final if r["kind"] == "S"]:
        sig = [x for x, _ in r["signers"]]
        ov = overlaps(r)
        out.append(f"- **{r['id']}. {r['shared']}** *({len({bl[x][0] for x in sig})} editors name "
                   f"this{' · ' + ov if ov else ''})*  ")
        for x, _ in r["signers"]:
            out.append(f"  - **{x}** ({bl[x][0]}): {bl[x][1].get('CLAIM', '')}")
        nons = [x for x, _ in r["nonsigners"]]
        if nons:
            out.append(f"  - *Proposed, did not sign: {', '.join(nons)}*")
    out += ["", "## Drag votes (chapter map)", "",
            "| ch | " + " | ".join(letter[m] for m in models) + " | votes |",
            "|---|" + "---|" * (len(models) + 1)]
    parsed = L["parsed"]
    chs = sorted(set().union(*(parsed[m]["drag"].keys() for m in models)))
    for n in chs:
        v = [parsed[m]["drag"].get(n, "—") for m in models]
        k = sum(1 for x in v if x in ("some", "heavy"))
        cell = f"**{k}**" if k >= 2 else str(k)
        out.append(f"| {n} | " + " | ".join(v) + f" | {cell} |")
    out += ["", "## Matching log", "",
            f"*{len(res['counted'])} pairs counted, {len(res['candidate'])} candidate pairs "
            f"(one matcher said same, or both said part-of the same way), "
            f"{len(res['cliques'])} groups put to sign-off.*", ""]
    for r in res["dropped"]:
        why = r.get("error") or "; ".join(f"{x}: {w}" for x, w in r["nonsigners"])
        out.append(f"- Dropped at sign-off (fewer than two editors signed): "
                   f"{' '.join(r['members'])} — “{r['shared']}” — {why}")
    for line in res["log"]:
        out.append(f"- {line}")
    (d / "consensus.md").write_text("\n".join(out) + "\n", encoding="utf-8")



# --------------------------------------------------------------------- reconcile
def reconcile(args) -> None:
    """Stage 2: set the shared findings against the plan and prior rulings. Runs IN
    the repo (read-only) so the model can search meta/, triage and the metrics."""
    import subprocess as sp
    d = target_dir(args.volume, args.through)
    cons = d / "consensus.md"
    if not cons.exists():
        raise SystemExit(f"run consensus first ({cons.relative_to(REPO)})")
    system = (ROOT / "prompts" / "reconcile.md").read_text(encoding="utf-8")
    body = cons.read_text(encoding="utf-8")
    body = body.split("## Drag votes")[0]
    prompt = (system + "\n\n---\n\nVolume under review: " + d.name +
              ". The findings (with each editor's evidence and question):\n\n" + body)
    out = d / f"reconcile.{args.model}.md"
    if not args.model.startswith("gpt-"):
        raise SystemExit("reconcile runs on the codex lane (gpt-*) in the repo")
    print(f"[reconcile] {d.relative_to(REPO)} · {args.model} · read-only in repo", flush=True)
    r = sp.run(["codex", "exec", "-m", args.model, "-s", "read-only", "-C", str(REPO),
                "-c", f"model_reasoning_effort={args.effort}", "-o", str(out), "-"],
               input=prompt, capture_output=True, text=True, timeout=7200)
    if r.returncode != 0 or not out.exists():
        raise SystemExit(f"codex failed: {(r.stderr or r.stdout)[-800:]}")
    head = (f"*structural-reconcile-v1 · {d.name} · model {args.model} · consensus "
            f"{sha(body)[:12]} · prompt {sha(system)[:12]} · {date.today().isoformat()}*\n\n")
    out.write_text(head + out.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"wrote {out.relative_to(REPO)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("diagnose")
    d.add_argument("--volume", type=int, required=True)
    d.add_argument("--through", action="store_true")
    d.add_argument("--models", nargs="+", default=["gpt-5.6-sol", "claude-opus-5-5"])
    d.add_argument("--effort", default="high")
    d.add_argument("--fresh", action="store_true")
    d.add_argument("--paid", action="store_true",
                   help="allow OpenRouter lanes (author-authorized runs only)")
    d.add_argument("--dry-run", action="store_true")
    d.add_argument("--no-synopses", action="store_true",
                   help="leave out planned-chapter synopses (audits/structural/synopses/)")
    c = sub.add_parser("consensus")
    c.add_argument("--volume", type=int, required=True)
    c.add_argument("--through", action="store_true")
    c.add_argument("--no-synopses", action="store_true",
                   help="match letters diagnosed without synopses")
    c.add_argument("--matchers", nargs="+", default=DEFAULT_MATCHERS,
                   help="pairwise matchers that vote (subscription lanes only)")
    c.add_argument("--matcher", default=None,
                   help="single matcher (old flag): no vote, a pair counts when it says same")
    c.add_argument("--signoff-model", default=SIGNOFF_MODEL)
    c.add_argument("--effort", default="medium", help="codex reasoning effort for matchers")
    c.add_argument("--jobs", type=int, default=6, help="parallel matcher/sign-off calls")
    c.add_argument("--rematch", action="store_true", help="ignore cached matcher outputs")
    c.add_argument("--letters-bundle", metavar="SHA",
                   help="use letters diagnosed from this (older) bundle instead of the current one")
    r = sub.add_parser("reconcile")
    r.add_argument("--volume", type=int, required=True)
    r.add_argument("--through", action="store_true")
    r.add_argument("--model", default="gpt-5.6-sol")
    r.add_argument("--effort", default="high")
    args = ap.parse_args()
    if args.cmd == "reconcile":
        reconcile(args)
    if args.cmd == "diagnose":
        diagnose(args)
    elif args.cmd == "consensus":
        consensus(args)


if __name__ == "__main__":
    main()
