#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex"]
# ///
"""Score structural-consensus matchers against the gold pairs.

Gold: audits/structural/gold/match-gold.toml — labelled pairs of findings named by
scope + model + finding number (stable across the per-run letter shuffle).

Configurations (repeat --config; default: all four pipeline configs):
  pairs:<model>   one pairwise matcher alone: predicted same = it says `same`
  vote            the two-matcher vote (same+same, or same+part-of): counted pairs
  pipeline        the final consensus: both findings sign the same group after sign-off
  groups:<name>   a saved group-style matcher output named with --groups (old matchers)

Pipeline configs run tools/structural_edit.match_pipeline on each gold scope's letters,
through the same cache as `structural_edit.py consensus`, so after a consensus run they
cost nothing. --cached-only refuses any model call.

Saved group outputs: --groups NAME=PATTERN, where PATTERN contains {scope}, e.g.
  --groups generous=/tmp/consensus-old/{scope}.match.txt --transitive generous
  --groups strict=/tmp/consensus-strict/{scope}/consensus.match.claude-opus-5-5.txt
The letter legend is read from the consensus.md beside the match file (`X.match.txt`
→ `X.consensus.md`, else `consensus.md` in the same directory). --transitive NAME merges
groups that share a finding, as the old generous matcher did.

Scoring. Positive = gold `same`. Precision = predicted-same pairs that are gold same /
all predicted-same pairs; recall = gold-same pairs predicted same / all gold-same pairs.
`part-of` is NOT positive for the headline numbers: a part-of predicted as same counts
against precision. The "lenient" line treats gold part-of as positive too (it then
adds to recall when predicted same, and stops counting against precision). Each
configuration also prints a confusion table, gold label × predicted label, and the
numbers on the author-confirmed (non-provisional) pairs alone.

Usage:
  tools/structural_match_eval.py
  tools/structural_match_eval.py --config pairs:claude-opus-5-5 --config vote --cached-only
  tools/structural_match_eval.py --config groups:generous --config groups:strict \\
      --groups generous=/tmp/consensus-old/{scope}.match.txt --transitive generous \\
      --groups strict=/tmp/consensus-strict/{scope}/consensus.match.claude-opus-5-5.txt
"""
from __future__ import annotations

import argparse
import re
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import structural_edit as se  # noqa: E402

GOLD = REPO / "audits" / "structural" / "gold" / "match-gold.toml"
GOLD_LABELS = ("same", "part-of", "related", "different")


def load_gold(path: Path) -> tuple[dict, list[dict]]:
    g = tomllib.loads(path.read_text(encoding="utf-8"))
    pairs = []
    for p in g.get("pair", []):
        ma, na = p["a"].split()
        mb, nb = p["b"].split()
        pairs.append({**p, "ma": ma, "na": na, "mb": mb, "nb": nb})
    return g["scopes"], pairs


def scope_letters(scopes: dict, scope: str) -> tuple[Path, dict]:
    s = scopes[scope]
    d = se.target_dir(s["volume"], s.get("through", False))
    return d, se.load_letters(d, s["letters_bundle"][:12])


def to_label(L: dict, model: str, num: str) -> str | None:
    if model not in L["letter"]:
        return None
    return f"{L['letter'][model]}{'S' if num.startswith('S') else ''}{num[1:]}"


def check_claim(L: dict, lab: str, prefix: str) -> bool:
    f = L["by_label"].get(lab)
    return bool(f) and se._norm(f[1].get("CLAIM", "")).startswith(se._norm(prefix))


def groups_from_file(path: Path, transitive: bool) -> tuple[dict, list[set]]:
    """(letter → model, groups of (model, 'F3'/'S2')) from a saved group-style output."""
    name = path.name
    legend = (path.with_name(name.replace(".match.txt", ".consensus.md"))
              if name.endswith(".match.txt") and not name.startswith("consensus.")
              else path.with_name("consensus.md"))
    head = legend.read_text(encoding="utf-8")
    lm = {k: v.rstrip(".") for k, v in re.findall(r"\b([A-Z]) = ([\w.\-]+)", head.split("\n## ")[0])}
    raw = path.read_text(encoding="utf-8")
    groups = []
    for _, ids in re.findall(r"^\s*`?([FS]):\s*([^|\n]*)", raw, re.M):
        g = set()
        for x in re.findall(r"[A-Z]S?\d+", ids):
            if x[0] in lm:
                g.add((lm[x[0]], ("S" if "S" in x[1:] else "F") + re.sub(r"\D", "", x)))
        if len(g) >= 2:
            groups.append(g)
    if transitive:
        merged: list[set] = []
        for g in groups:
            hit = [m for m in merged if m & g]
            for m in hit:
                merged.remove(m)
            merged.append(set(g).union(*hit))
        groups = merged
    return lm, groups


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter,
                                 epilog=(__doc__ or "\n\n").split("\n\n", 1)[1])
    ap.add_argument("--gold", type=Path, default=GOLD)
    ap.add_argument("--config", action="append", default=None)
    ap.add_argument("--matchers", nargs="+", default=se.DEFAULT_MATCHERS)
    ap.add_argument("--signoff-model", default=se.SIGNOFF_MODEL)
    ap.add_argument("--groups", action="append", default=[], metavar="NAME=PATTERN")
    ap.add_argument("--transitive", action="append", default=[], metavar="NAME")
    ap.add_argument("--cached-only", action="store_true", help="never call a model")
    ap.add_argument("--confirmed-only", action="store_true",
                    help="score only the author-confirmed pairs")
    args = ap.parse_args()
    configs = args.config or [f"pairs:{m}" for m in args.matchers] + ["vote", "pipeline"]
    group_src = dict(x.split("=", 1) for x in args.groups)
    if args.cached_only:
        def refuse(*_a, **_k):
            raise RuntimeError("--cached-only: a model call was needed (cache miss)")
        se.run_model = refuse

    scopes, gold = load_gold(args.gold)
    if args.confirmed_only:
        gold = [p for p in gold if not p.get("provisional", True)]
    used = sorted({p["scope"] for p in gold}, key=list(scopes).index)
    letters = {s: scope_letters(scopes, s) for s in used}
    for p in gold:
        _, L = letters[p["scope"]]
        p["la"], p["lb"] = to_label(L, p["ma"], p["na"]), to_label(L, p["mb"], p["nb"])
        for side in ("a", "b"):
            lab = p["l" + side]
            if not lab or lab not in L["by_label"]:
                print(f"WARN {p['scope']} {p[side]}: not found in the letters", file=sys.stderr)
            elif p.get(side + "_claim") and not check_claim(L, lab, p[side + "_claim"]):
                print(f"WARN {p['scope']} {p[side]}: claim no longer starts "
                      f"“{p[side + '_claim']}” (letter re-diagnosed?)", file=sys.stderr)

    pipe_cache: dict = {}

    def pipeline(scope: str, signoff: bool) -> dict:
        key = (scope, signoff)
        if key not in pipe_cache:
            d, L = letters[scope]
            pipe_cache[key] = se.match_pipeline(L, d, args.matchers, args.signoff_model,
                                                signoff=signoff)
        return pipe_cache[key]

    def predict(cfg: str, p: dict) -> str:
        scope, la, lb = p["scope"], p["la"], p["lb"]
        k = frozenset((la, lb))
        if cfg.startswith("pairs:"):
            m = cfg.split(":", 1)[1]
            if m not in args.matchers:
                raise SystemExit(f"{m} is not one of --matchers")
            j = pipeline(scope, False)["judg"][m].get(k)
            return j[0] if j else "different"
        if cfg == "vote":
            r = pipeline(scope, False)
            if k in r["counted"]:
                return "same"
            if k in r["candidate"]:
                return "split"
            labs = {v[0] for v in r["detail"].get(k, {}).values()}
            return "part-of" if labs == {"part-of"} else ("related" if labs else "different")
        if cfg == "pipeline":
            r = pipeline(scope, True)
            for g in r["final"]:
                s = {x for x, _ in g["signers"]}
                if la in s and lb in s:
                    return "same"
            return "no"
        if cfg.startswith("groups:"):
            name = cfg.split(":", 1)[1]
            path = Path(group_src[name].format(scope=scope))
            if not path.exists():
                return "n/a"
            _, gs = groups_from_file(path, name in args.transitive)
            a, b = (p["ma"], p["na"]), (p["mb"], p["nb"])
            return "same" if any(a in g and b in g for g in gs) else "no"
        raise SystemExit(f"unknown config {cfg}")

    for cfg in configs:
        rows = []
        for p in gold:
            if not p["la"] or not p["lb"]:
                continue
            rows.append((p, predict(cfg, p)))
        rows = [(p, y) for p, y in rows if y != "n/a"]

        def score(rs, positives):
            tp = sum(1 for p, y in rs if y == "same" and p["label"] in positives)
            fp = sum(1 for p, y in rs if y == "same" and p["label"] not in positives)
            pos = sum(1 for p, _ in rs if p["label"] in positives)
            prec = tp / (tp + fp) if tp + fp else float("nan")
            rec = tp / pos if pos else float("nan")
            return f"precision {prec:.2f} ({tp}/{tp + fp}) · recall {rec:.2f} ({tp}/{pos})"

        print(f"\n== {cfg}  ({len(rows)} pairs)")
        print(f"   strict  (positive = same):          {score(rows, {'same'})}")
        print(f"   lenient (positive = same, part-of): {score(rows, {'same', 'part-of'})}")
        conf = [(p, y) for p, y in rows if not p.get("provisional", True)]
        if conf:
            print(f"   author-confirmed only ({len(conf)}):       {score(conf, {'same'})}")
        preds = sorted({y for _, y in rows}, key=lambda y: (y != "same", y))
        print("   gold \\ predicted  " + "".join(f"{y:>10}" for y in preds))
        for g in GOLD_LABELS:
            cells = [sum(1 for p, y in rows if p["label"] == g and y == x) for x in preds]
            if sum(cells):
                print(f"   {g:<17}" + "".join(f"{c:>10}" for c in cells))
        wrong = [(p, y) for p, y in rows
                 if (y == "same") != (p["label"] == "same") and not
                 (p["label"] == "part-of" and y == "part-of")]
        for p, y in wrong:
            tag = "" if p.get("provisional", True) else " [confirmed]"
            print(f"   miss{tag}: {p['scope']} {p['a']} ~ {p['b']}: gold {p['label']}, got {y}")


if __name__ == "__main__":
    main()
