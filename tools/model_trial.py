#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex"]
# ///
"""Model trial — screen a candidate reader against the CONSENSUS, never against one model
(author 2026-12-26).

  facts    The candidate extracts the fact memory to boundary B exactly as a [facts.slots]
           slot would (same prompt, same quote verification), into a sandbox under
           audits/model-trials/ — no live checkpoint or slot cache is touched. Its claims are
           then grouped with the consensus checkpoint's admitted facts by the consensus
           matcher, and scored:
             on-page    share of its claims whose quote is on the page
             recall     share of consensus facts it also found
             agreement  share of its on-page claims that match a consensus fact
           A claim outside the consensus is not an error: the consensus admits only what
           2 of 4 slots agreed on. Unmatched claims are listed for the author to read.
           Long context is the same command at a later boundary (e.g. --to 50).

  capture  Reads a candidate's existing capture gates for one persona and volume and sets
           them beside the consensus of the reference lanes (every other lane with a full
           volume for that persona): does it dip where the panel dips? The screen is the
           overlap of its 5 lowest chapters with the panel's 5 lowest; Spearman's rho is a
           footnote. The verdict is the author's read of what it wrote, not these numbers.

Every result is appended to audits/model-trials/scorecard.md.

  tools/model_trial.py facts --model qwen3.8-27b --to 30 --paid
  tools/model_trial.py capture --model muse-ember-1.1 --persona poly-romance --volume 1
"""
from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Mapping
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import capture_gate  # noqa: E402
import checkpoint_audit  # noqa: E402
import checkpoint_bundle  # noqa: E402
import cold_read_config  # noqa: E402
import fact_consensus as fc  # noqa: E402
import volume_scenes  # noqa: E402

OUT = REPO / "audits" / "model-trials"
SCORECARD = OUT / "scorecard.md"
CAPTURE = REPO / "reviews" / "capture-panel"


def append_scorecard(row: str, header: str) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    if not SCORECARD.exists():
        SCORECARD.write_text("# Model trials — scorecard\n\nScreens only; the author's read decides "
                             "(`tools/model_trial.py`).\n\n", encoding="utf-8")
    text = SCORECARD.read_text(encoding="utf-8")
    if header not in text:
        text += f"\n{header}\n"
    SCORECARD.write_text(text + row + "\n", encoding="utf-8")


# ---------------------------------------------------------------- facts
def facts(model: str, b: int, paid: bool, force: bool, effort: str = "medium") -> None:
    if model in cold_read_config.openrouter_models() and not paid:
        raise SystemExit(f"{model} is a paid OpenRouter lane: pass --paid only with the "
                         "author's authorization")
    ck = fc.ROOT / f"ck-ch{b:03d}.json"
    if not ck.exists():
        raise SystemExit(f"no consensus checkpoint {ck.relative_to(REPO)}: pick a minted boundary")
    stale, why = fc.needs_remint(b)
    print(f"consensus ck-ch{b:03d}: {'NEEDS RE-MINT — ' if stale else 'current for facts — '}{why}",
          flush=True)
    if stale:
        raise SystemExit("the consensus is out of date for facts at this boundary; re-mint it "
                         "first (tools/fact_consensus.py --to B --if-needed) or pick another")
    consensus = [c for c in json.loads(ck.read_text(encoding="utf-8"))["admitted"]
                 if c["section"] != "POV"]

    page = checkpoint_bundle.build_reader_bundle(b, start=1)
    page_sha, page_norm = fc.sha(page), checkpoint_audit.words(page)
    d = OUT / model / f"ck-ch{b:03d}"
    d.mkdir(parents=True, exist_ok=True)
    live_root = fc.ROOT
    fc.ROOT = d                      # sandbox: the slot cache lands in the trial dir
    fc.OR_EFFORT = effort
    try:
        raw = fc.extract("trial", model, b, page, page_sha, force)
    finally:
        fc.ROOT = live_root
    claims, parsed = fc.parse_claims(raw, page_norm)
    cand = [c for c in claims if c["section"] != "POV"]
    print(f"  {model}: {len(claims)}/{parsed} claims on the page", flush=True)

    matcher = str(fc.settings().get("matcher", "claude-opus-5-5"))
    groups = fc.match({"A": consensus, "B": cand}, matcher, b)
    hit_a, hit_b = set(), set()
    for line in groups.splitlines():
        ids = fc.GROUP_TOKEN.findall(line)
        la = {int(n) for l, n in ids if l == "A"}
        lb = {int(n) for l, n in ids if l == "B"}
        if la and lb:
            hit_a |= la
            hit_b |= lb
    recall = len(hit_a) / max(1, len(consensus))
    agree = len(hit_b) / max(1, len(cand))
    onpage = len(claims) / max(1, parsed)
    missed = [c for i, c in enumerate(consensus, 1) if i not in hit_a]
    extra = [c for i, c in enumerate(cand, 1) if i not in hit_b]

    (d / "groups.txt").write_text(groups + "\n", encoding="utf-8")
    rep = [f"# {model} — facts through ch{b} vs consensus ck-ch{b:03d} ({date.today().isoformat()})\n",
           f"- on-page: {len(claims)}/{parsed} = {onpage:.1%}",
           f"- recall (consensus facts it found): {len(hit_a)}/{len(consensus)} = {recall:.1%}",
           f"- agreement (its claims matching a consensus fact): {len(hit_b)}/{len(cand)} = {agree:.1%}",
           f"- matcher: {matcher} · extraction effort: {effort}\n",
           "## Consensus facts it missed\n"] + \
          [f"- ch{c['ch']} [{c['section']}] {c['text']}" for c in missed] + \
          ["\n## Its claims outside the consensus (not errors; read for misreadings)\n"] + \
          [f"- ch{c['ch']} [{c['section']}] {c['text']} — \"{c['quote']}\"" for c in extra]
    (d / "report.md").write_text("\n".join(rep) + "\n", encoding="utf-8")
    (d / "result.json").write_text(json.dumps({
        "model": model, "boundary": b, "parsed": parsed, "on_page": len(claims),
        "consensus": len(consensus), "recall_hits": len(hit_a), "candidate": len(cand),
        "agree_hits": len(hit_b), "matcher": matcher, "effort": effort, "date": date.today().isoformat()},
        indent=1) + "\n", encoding="utf-8")
    append_scorecard(
        f"| {model} | ch{b} | {onpage:.1%} ({len(claims)}/{parsed}) | {recall:.1%} | {agree:.1%} | "
        f"{date.today().isoformat()} | `{(d / 'report.md').relative_to(REPO)}` |",
        "## Facts vs consensus\n\n| model | boundary | on-page | recall | agreement | date | report |\n"
        "|---|---|---|---|---|---|---|")
    print(f"  recall {recall:.1%} · agreement {agree:.1%} · on-page {onpage:.1%} → "
          f"{(d / 'report.md').relative_to(REPO)}", flush=True)


# ---------------------------------------------------------------- capture
def lane_scores(model: str, persona: str, chapters: list[int]) -> dict[int, int] | None:
    d = CAPTURE / model / "dag" / persona
    out = {}
    for n in chapters:
        f = d / f"gate-ch{n:03d}.md"
        if not f.exists():
            return None
        v = capture_gate.score(capture_gate.parse_fields(f.read_text(encoding="utf-8")).get("CAPTURE"))
        if v is None:
            return None
        out[n] = v
    return out


def ranks(xs: list[float]) -> list[float]:
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a: list[float], b: list[float]) -> float | None:
    ra, rb = ranks(a), ranks(b)
    n = len(a)
    ma, mb = sum(ra) / n, sum(rb) / n
    va = sum((x - ma) ** 2 for x in ra)
    vb = sum((y - mb) ** 2 for y in rb)
    if not va or not vb:
        return None
    return sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / (va * vb) ** 0.5


def lowest(scores: Mapping[int, float], k: int = 5) -> set[int]:
    return {n for n, _ in sorted(scores.items(), key=lambda t: (t[1], t[0]))[:k]}


def capture(model: str, persona: str, vol: int, exclude: list[str]) -> None:
    chapters = [volume_scenes.chapter_number(s) for s in volume_scenes.volume_slugs(vol)]
    cand = lane_scores(model, persona, chapters)
    if cand is None:
        raise SystemExit(f"{model}:{persona} has no complete Volume {vol} (a STOP ends a lane; "
                         "read its gates instead)")
    refs = {}
    for md in sorted(p.name for p in CAPTURE.iterdir() if (p / "dag" / persona).is_dir()):
        if md in (model, *exclude) or md.startswith("_"):
            continue
        s = lane_scores(md, persona, chapters)
        if s:
            refs[md] = s
    if len(refs) < 2:
        raise SystemExit(f"fewer than two reference lanes with a full Volume {vol} for {persona}")
    panel = {n: sum(r[n] for r in refs.values()) / len(refs) for n in chapters}
    lo_c, lo_p = lowest(cand), lowest(panel)
    rho = spearman([cand[n] for n in chapters], [panel[n] for n in chapters])
    mean = sum(cand.values()) / len(cand)
    spread = (sum((v - mean) ** 2 for v in cand.values()) / len(cand)) ** 0.5
    line = (f"| {model} | {persona} | {vol} | {len(lo_c & lo_p)}/5 | "
            f"{'—' if rho is None else f'{rho:.2f}'} | {mean:.2f} / {spread:.2f} | "
            f"{', '.join(sorted(refs))} | {date.today().isoformat()} |")
    print(f"refs: {', '.join(sorted(refs))}")
    print(f"panel's 5 lowest: {sorted(lo_p)} · {model}'s: {sorted(lo_c)} · overlap {len(lo_c & lo_p)}/5")
    print(f"spearman rho (footnote): {'undefined (no spread)' if rho is None else f'{rho:.2f}'} · "
          f"mean {mean:.2f} · sd {spread:.2f}")
    append_scorecard(line, "## Capture vs panel consensus (CAPTURE score)\n\n| model | persona | "
                     "volume | low-5 overlap | rho | mean / sd | reference lanes | date |\n"
                     "|---|---|---|---|---|---|---|---|")


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("facts")
    f.add_argument("--model", required=True)
    f.add_argument("--to", type=int, required=True)
    f.add_argument("--paid", action="store_true")
    f.add_argument("--force", action="store_true", help="re-extract even if the sandbox has it")
    f.add_argument("--effort", default="medium", help="OpenRouter reasoning effort (low|medium|high)")
    c = sub.add_parser("capture")
    c.add_argument("--model", required=True)
    c.add_argument("--persona", default="rom-grad-bicurious")
    c.add_argument("--volume", type=int, default=1)
    c.add_argument("--exclude", nargs="*", default=[],
                   help="reference lanes to leave out (e.g. other candidates)")
    a = ap.parse_args()
    if a.cmd == "facts":
        facts(a.model, a.to, a.paid, a.force, a.effort)
    else:
        capture(a.model, a.persona, a.volume, a.exclude)


if __name__ == "__main__":
    main()
