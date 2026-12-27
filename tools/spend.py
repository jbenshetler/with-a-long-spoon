#!/usr/bin/env python3
"""Sum the paid-call ledger (audits/spend/*.jsonl, written by cold_read.record_spend).

  tools/spend.py                       # this month, by model
  tools/spend.py --since 2026-12-26    # from a date (UTC), by model
  tools/spend.py --by tool day         # group by any fields: day tool model route label
  tools/spend.py --grep capture        # only labels containing this text

Every paid OpenRouter and direct-Google call is in the ledger; subscription lanes
(claude -p, codex) report no usage and are not. Google costs are estimates (usd_estimated).
"""
from __future__ import annotations

import argparse
import json
from collections import defaultdict
from datetime import date
from pathlib import Path

LEDGER = Path(__file__).resolve().parent.parent / "audits" / "spend"


def rows(since: str | None):
    for f in sorted(LEDGER.glob("*.jsonl")):
        for line in f.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            r = json.loads(line)
            r["day"] = r["ts"][:10]
            if since and r["day"] < since:
                continue
            yield r


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--since", default=date.today().strftime("%Y-%m-01"),
                    help="YYYY-MM-DD, UTC (default: first of this month)")
    ap.add_argument("--by", nargs="+", default=["model"],
                    help="group by: day tool model route label (default: model)")
    ap.add_argument("--grep", default="", help="only labels containing this text")
    a = ap.parse_args()
    groups = defaultdict(lambda: [0, 0.0, 0, 0, False])   # calls, usd, in, out, has unknown
    for r in rows(a.since):
        if a.grep and a.grep not in r.get("label", ""):
            continue
        k = tuple(str(r.get(f, "?")) for f in a.by)
        g = groups[k]
        g[0] += 1
        if r.get("usd") is None:
            g[4] = True
        else:
            g[1] += float(r["usd"])
        g[2] += int(r.get("input") or 0)
        g[3] += int(r.get("output") or 0)
    if not groups:
        print(f"no ledger rows since {a.since}" + (f" matching {a.grep!r}" if a.grep else ""))
        return
    w = max(len(" · ".join(k)) for k in groups)
    total = 0.0
    for k, (n, usd, tin, tout, unknown) in sorted(groups.items(), key=lambda t: -t[1][1]):
        total += usd
        flag = " (+ calls with unknown cost)" if unknown else ""
        print(f"{' · '.join(k):<{w}}  {n:>5} calls  ${usd:>8.3f}  in {tin:>11,}  out {tout:>10,}{flag}")
    print(f"{'TOTAL':<{w}}  {sum(g[0] for g in groups.values()):>5} calls  ${total:>8.3f}  "
          f"since {a.since}")


if __name__ == "__main__":
    main()
