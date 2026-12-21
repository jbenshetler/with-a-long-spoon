#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex", "google-genai"]
# ///
"""Jacket buying panel — simulated readers choose which jacket they would buy, with the
order shuffled every time, across models and repetitions, so the result is a
distribution rather than one opinion (author design 2026-12-18).

Each call: one reader persona (reviews/capture-panel/personas/<p>.md) as the system
prompt; the user turn shows the finished jackets in a fresh random order, labelled A, B,
C…, plus a "none of these" option, and asks for JSON: which one she would buy, a 1-5
likelihood for each, why, and what nearly put her off. Personas get only their own
description and the jacket text — never the book or the plan.

Readers and what success means:
  rom-grad-bicurious, fsog-refugee  targets: a high buy rate
  dark-romance                     the reader to warn off: success is "none"
  sapphic-reader                   secondary target (author 2026-12-20): a buy rate, and
                                   no answer expecting more between the women than the
                                   volume delivers; read her "nearly put off" lines

Report: buy share and mean likelihood per jacket, per persona and per model, with a 90%
interval on the buy share; and the pick share by POSITION, which measures the models'
position bias (the shuffling cancels it in the jacket numbers).

Lanes as in jacket_tournament.py: claude-* headless subscription, gpt-* codex, anything
with a provider_model OpenRouter (PAID: --paid only with the author's authorization).

  tools/jacket_panel.py --volume 2 --jackets a.md b.md c.md --dry-run
  tools/jacket_panel.py --volume 2 --jackets a.md b.md c.md --paid
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import jacket_tournament as jt  # noqa: E402

PERSONAS = ["rom-grad-bicurious", "fsog-refugee", "dark-romance", "sapphic-reader"]
MODELS = ["gpt-5.6-sol", "claude-sonnet-5-5", "deepseek-v4.1-flash-1214", "glm-5.3",
          "kimi-k3.1-pro"]

ASK = """You are browsing an online bookstore for your next read. These are the descriptions
of a few books, {which}. Read them as you really would, as the reader described in
your instructions.

{body}

Which ONE would you actually buy? If none of them, say so. Return JSON only:
{{"buy": "A" | "B" | ... | "none",
 "likelihood": {{"A": 1-5, ...every label}},
 "why": "one or two sentences, in your own voice",
 "nearly_put_off": "what almost stopped you, or nothing"{extra}}}"""

ORDINAL = {1: "first", 2: "second", 3: "third", 4: "fourth", 5: "fifth"}
# Asked of the sapphic reader only (author 2026-12-20): what she expects between the
# women, sorted by hand against the volume's rung (matches / overshoots / undershoots).
BETWEEN_WOMEN = {"sapphic-reader": (
    ',\n "between_women": "in one sentence: in the book you chose (or, if none, the one '
    'that came closest), what do you expect to happen between the women, and roughly '
    'how far in?"')}


def which(volume: int) -> str:
    if volume == 1:
        return "each the first book in a series"
    return (f"each the {ORDINAL.get(volume, str(volume) + 'th')} book in a series "
            "(you have not read the earlier ones)")


def one(job):
    persona, model, rep, labels_texts, paid, volume = job
    order = list(labels_texts)
    rng = random.Random(f"{persona}|{model}|{rep}")
    rng.shuffle(order)
    letters = [chr(65 + i) for i in range(len(order))]
    body = "\n\n".join(f"--- {L} ---\n{labels_texts[k]}" for L, k in zip(letters, order))
    system = (jt.PERSONAS / f"{persona}.md").read_text(encoding="utf-8")
    label = f"panel-{persona}-{model}-{rep}"
    try:
        raw = jt.call(model, system, ASK.format(body=body, which=which(volume),
                                                extra=BETWEEN_WOMEN.get(persona, "")), label, paid)
        m = re.search(r"\{.*\}", raw, re.S)
        data = json.loads(m.group(0)) if m else {}
    except Exception as e:  # noqa: BLE001
        return {"persona": persona, "model": model, "rep": rep, "error": str(e)}
    to_key = dict(zip(letters, order))
    buy = data.get("buy", "")
    buy = buy.strip().upper()[:1] if isinstance(buy, str) and buy.strip().lower() != "none" else "none"
    lik = {}
    for L, v in (data.get("likelihood") or {}).items():
        if L.strip().upper()[:1] in to_key:
            try:
                lik[to_key[L.strip().upper()[:1]]] = float(v)
            except (TypeError, ValueError):
                pass
    return {"persona": persona, "model": model, "rep": rep, "order": order,
            "buy": to_key.get(buy, "none"), "buy_position": letters.index(buy) if buy in letters else None,
            "likelihood": lik, "why": data.get("why", ""),
            "nearly_put_off": data.get("nearly_put_off", ""),
            **({"between_women": data.get("between_women", "")} if persona in BETWEEN_WOMEN else {})}


def interval(k: int, n: int) -> str:
    """Wilson 90% interval for a share."""
    if not n:
        return "—"
    z, p = 1.645, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return f"{p:.0%} ({max(0, c - h):.0%}–{min(1, c + h):.0%})"


def report(results, keys) -> str:
    ok = [r for r in results if "error" not in r]
    out = [f"# Jacket buying panel — {len(ok)} answers ({len(results) - len(ok)} failed)\n"]
    for persona in dict.fromkeys(r["persona"] for r in results):
        rs = [r for r in ok if r["persona"] == persona]
        if not rs:
            continue
        out.append(f"## {persona} ({len(rs)} answers)\n")
        out.append("| jacket | buys (90% CI) | mean likelihood |")
        out.append("|---|---|---|")
        for k in keys + ["none"]:
            n = sum(1 for r in rs if r["buy"] == k)
            ls = [r["likelihood"][k] for r in rs if k in r.get("likelihood", {})]
            out.append(f"| {k} | {interval(n, len(rs))} | "
                       f"{(sum(ls) / len(ls)):.2f} |" if ls else f"| {k} | {interval(n, len(rs))} | — |")
        bym = defaultdict(lambda: defaultdict(int))
        for r in rs:
            bym[r["model"]][r["buy"]] += 1
        out.append("\nBy model: " + "; ".join(
            f"{m}: " + ", ".join(f"{k} {c}" for k, c in sorted(v.items())) for m, v in bym.items()))
        out.append("\nNearly put off:")
        for r in rs[:12]:
            if r.get("nearly_put_off") and r["nearly_put_off"].lower() not in ("nothing", "none"):
                out.append(f"- ({r['model']}, chose {r['buy']}) {r['nearly_put_off']}")
        bw = [r for r in rs if r.get("between_women")]
        if bw:
            out.append("\nExpects between the women (sort by hand against the volume's rung):")
            for k in keys + ["none"]:
                for r in bw:
                    if r["buy"] == k:
                        out.append(f"- ({r['model']}, chose {k}) {r['between_women']}")
        out.append("")
    pos = defaultdict(int)
    for r in ok:
        if r.get("buy_position") is not None:
            pos[r["buy_position"]] += 1
    tot = sum(pos.values())
    out.append("## Position bias (share of picks by slot shown; even = no bias)\n")
    out.append(", ".join(f"slot {chr(65 + p)}: {interval(c, tot)}" for p, c in sorted(pos.items())))
    return "\n".join(out) + "\n"


def main() -> None:
    sys.stdout.reconfigure(line_buffering=True)
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--volume", type=int, required=True)
    ap.add_argument("--jackets", nargs="+", required=True)
    ap.add_argument("--personas", nargs="+", default=PERSONAS)
    ap.add_argument("--models", nargs="+", default=MODELS)
    ap.add_argument("--reps", type=int, default=5)
    ap.add_argument("--paid", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    texts = {Path(f).stem: Path(f).read_text(encoding="utf-8").strip() for f in a.jackets}
    jobs = [(p, m, r, texts, a.paid, a.volume) for p in a.personas for m in a.models
            for r in range(a.reps)]
    paid = [m for m in a.models if not m.startswith(("claude-", "gpt-"))]
    print(f"[panel] Book {a.volume} · jackets {', '.join(texts)} · {len(jobs)} calls "
          f"({len(a.personas)} personas × {len(a.models)} models × {a.reps}) · "
          f"paid lanes: {', '.join(paid) or 'none'}")
    if a.dry_run:
        return
    if paid and not a.paid:
        raise SystemExit("paid lanes present; pass --paid only with the author's authorization")
    rd = REPO / "audits" / "jacket" / f"vol{a.volume}" / f"panel-{datetime.now():%Y%m%d-%H%M}"
    rd.mkdir(parents=True, exist_ok=True)
    for k, t in texts.items():
        (rd / f"{k}.md").write_text(t + "\n")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(one, jobs))
    (rd / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
    rep = report(results, list(texts))
    (rd / "report.md").write_text(rep)
    print(rep)
    print(f"wrote {(rd / 'report.md').relative_to(REPO)}")


if __name__ == "__main__":
    main()
