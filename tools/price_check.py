#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# ///
"""Snapshot + diff OpenRouter prices for the book's paid reader lanes.

The OpenRouter API (GET /api/v1/models) returns ONLY current pricing — there is
no field for a scheduled/announced future change. So the only way to catch a
price move (e.g. the Google lanes doubling) is to snapshot now and diff later.

This tool reads every reader lane in ensemble-config.toml that has a
`provider_model` (i.e. every OpenRouter/paid lane), fetches its current prompt
and completion price, and compares them to the saved baseline.

    tools/price_check.py              # fetch current prices, diff vs baseline, print
    tools/price_check.py --save       # also write current as the new baseline
    tools/price_check.py --json        # emit the current snapshot as JSON
    tools/price_check.py --fail-on-increase   # exit 2 if any lane rose (for cron)

Deterministic and free (one unauthenticated-shape GET; needs OPENROUTER_API_KEY).
It FLAGS price moves; it never edits the config. The author decides what to do
about a lane that got more expensive.

Baseline + archives live under audits/prices/ (the state dir convention for the
repo's deterministic revision tools).
"""
import argparse
import datetime
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cold_read_config  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
PRICES_DIR = ROOT / "audits" / "prices"
BASELINE = PRICES_DIR / "baseline.json"
HISTORY = PRICES_DIR / "history"

API_URL = "https://openrouter.ai/api/v1/models"


def fetch_models() -> dict:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY not set.")
    req = urllib.request.Request(API_URL, headers={"Authorization": f"Bearer {key}"})
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 (fixed https URL)
        data = json.load(r)
    return {m["id"]: m for m in data.get("data", [])}


def per_million(pricing: dict, field: str):
    v = pricing.get(field)
    if v is None:
        return None
    try:
        return round(float(v) * 1_000_000, 4)
    except (TypeError, ValueError):
        return None


def build_snapshot() -> dict:
    lanes = cold_read_config.openrouter_models()  # {config_id: provider_model}
    models = fetch_models()
    out = {}
    for cid, pm in sorted(lanes.items()):
        m = models.get(pm)
        if m is None:
            out[cid] = {"provider_model": pm, "in": None, "out": None, "missing": True}
            continue
        pr = m.get("pricing", {})
        out[cid] = {
            "provider_model": pm,
            "in": per_million(pr, "prompt"),
            "out": per_million(pr, "completion"),
        }
    return {
        "fetched": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "lanes": out,
    }


def fmt(v) -> str:
    return f'{"--":>10}' if v is None else f"{v:>10.4f}"


def delta_mark(now, base) -> str:
    if base is None:
        return "new"
    if now is None:
        return "gone"
    if now > base:
        return f"UP  {base:.4f}->{now:.4f}"
    if now < base:
        return f"dn  {base:.4f}->{now:.4f}"
    return "="


def report(snapshot: dict, baseline: dict | None) -> bool:
    base_lanes = (baseline or {}).get("lanes", {})
    rose = False
    hdr = f'{"lane":22}{"provider_model":34}{"$in/M":>10}{"$out/M":>10}   Δin / Δout vs baseline'
    print(hdr)
    print("-" * len(hdr))
    for cid, cur in snapshot["lanes"].items():
        b = base_lanes.get(cid, {})
        din = delta_mark(cur["in"], b.get("in"))
        dout = delta_mark(cur["out"], b.get("out"))
        if din.startswith("UP") or dout.startswith("UP"):
            rose = True
        flag = "  <== PRICE UP" if (din.startswith("UP") or dout.startswith("UP")) else ""
        miss = "  (not on OpenRouter now)" if cur.get("missing") else ""
        print(f'{cid:22}{cur["provider_model"]:34}{fmt(cur["in"])}{fmt(cur["out"])}   '
              f'in:{din}  out:{dout}{flag}{miss}')
    if baseline:
        print(f'\nbaseline fetched {baseline.get("fetched","?")}; current {snapshot["fetched"]}')
    else:
        print('\nno baseline yet — run with --save to record one.')
    return rose


def save_baseline(snapshot: dict) -> None:
    PRICES_DIR.mkdir(parents=True, exist_ok=True)
    if BASELINE.exists():
        HISTORY.mkdir(parents=True, exist_ok=True)
        try:
            prev = json.loads(BASELINE.read_text())
            stamp = prev.get("fetched", "unknown").replace(":", "").replace("-", "")
        except Exception:
            stamp = "unknown"
        (HISTORY / f"{stamp}.json").write_text(BASELINE.read_text())
    BASELINE.write_text(json.dumps(snapshot, indent=2) + "\n")
    print(f"baseline written: {BASELINE.relative_to(ROOT)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--save", action="store_true",
                    help="write current prices as the new baseline (archives the old to history/)")
    ap.add_argument("--json", action="store_true",
                    help="print the current snapshot as JSON and exit (no diff)")
    ap.add_argument("--fail-on-increase", action="store_true",
                    help="exit 2 if any lane's price rose vs the baseline (for cron alerting)")
    args = ap.parse_args()

    snapshot = build_snapshot()

    if args.json:
        print(json.dumps(snapshot, indent=2))
        return

    baseline = json.loads(BASELINE.read_text()) if BASELINE.exists() else None
    rose = report(snapshot, baseline)

    if args.save:
        save_baseline(snapshot)

    if args.fail_on_increase and rose:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
