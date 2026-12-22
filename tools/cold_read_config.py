#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Shared cold-read panel, reader-memory, and ensemble configuration."""

from __future__ import annotations

import hashlib
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import tomllib

REPO = Path(__file__).resolve().parent.parent
REVIEWS_ROOT = REPO / "reviews" / "cold-read"
CONFIG_PATH = REVIEWS_ROOT / "ensemble-config.toml"


@lru_cache(maxsize=1)
def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open("rb") as handle:
        config = tomllib.load(handle)
    if config.get("version") != 1:
        raise ValueError(f"unsupported cold-read config version: {config.get('version')!r}")
    return config


def panel_models(*, fast: bool = False, include_available: bool = False) -> tuple[str, ...]:
    """The default panel; `include_available` adds the on-demand readers, whose
    reads are current and displayed but which run only when named."""
    key = "fast" if fast else "models"
    models = tuple(load_config()["panel"][key])
    return models + panel_available() if include_available and not fast else models


def panel_available() -> tuple[str, ...]:
    return tuple(load_config()["panel"].get("available", ()))


def panel_retired() -> tuple[str, ...]:
    return tuple(load_config()["panel"].get("retired", ()))


def capture_models(*, include_available: bool = False) -> tuple[str, ...]:
    """The capture-DAG roster (`[capture].models`) — the single source of truth.
    `include_available` adds the on-demand readers (run only when named)."""
    models = tuple(load_config()["capture"]["models"])
    extra = tuple(a for a in capture_available() if a not in models)
    return models + extra if include_available else models


def capture_available() -> tuple[str, ...]:
    return tuple(load_config()["capture"].get("available", ()))


def capture_retired() -> tuple[str, ...]:
    return tuple(load_config()["capture"].get("retired", ()))


def capture_default_persona() -> str:
    return str(load_config()["capture"].get("default_persona", "romance-graduate"))


def capture_default_lanes() -> tuple[tuple[str, str], ...]:
    """The (model, persona) pairs a bare capture run reads. If `[capture].default_lanes`
    is set (author ruling 2026-12-22), exactly those "model:persona" pairs; otherwise
    every `[capture].models` reader as `default_persona`. Anything else must be named
    with --lane."""
    cap = load_config()["capture"]
    if "default_lanes" in cap:
        out = []
        for spec in cap["default_lanes"]:
            m, sep, p = str(spec).partition(":")
            if not sep or not m or not p:
                raise SystemExit(f"[capture].default_lanes: bad entry {spec!r} (want MODEL:PERSONA)")
            if m not in cap["models"]:
                raise SystemExit(f"[capture].default_lanes: {m} is not in [capture].models")
            out.append((m, p))
        return tuple(out)
    persona = capture_default_persona()
    return tuple((m, persona) for m in capture_models())


def is_openrouter(model_id: str) -> bool:
    """True for a paid OpenRouter lane: a provider/model id, or an id whose reader
    block declares a `provider_model`."""
    return "/" in model_id or model_id in openrouter_models()


def openrouter_models() -> dict[str, str]:
    """model id -> OpenRouter provider model, for every reader block that declares one."""
    readers = load_config().get("readers", {})
    return {mid: s["provider_model"] for mid, s in readers.items() if s.get("provider_model")}


def reader_settings(model_id: str) -> dict[str, Any]:
    readers = load_config().get("readers", {})
    direct = readers.get(model_id)
    if direct is not None:
        return dict(direct)
    for settings in readers.values():
        if settings.get("provider_model") == model_id:
            return dict(settings)
    return {}


def openrouter_routing(model_id: str | None = None) -> dict[str, Any]:
    """The provider-routing block sent with an OpenRouter call.

    The `[openrouter]` floor filters the endpoint pool by numeric precision;
    see that block's comment in ensemble-config.toml for why it is not
    optional. A reader may override `quantizations` in its own
    `[readers."<id>"]` block: the filter protects against *third-party
    resellers* serving an open-weight model at reduced precision, which is
    not a risk that exists for a first-party proprietary model with a single
    vendor. An empty list disables the filter for that reader. A reader may
    also pin specific endpoints with `provider_order` (+ optional
    `allow_fallbacks`, default False); this is how a first-party-only pin
    makes an empty `quantizations` safe.

    Passing no `model_id` returns the bare floor."""
    block = dict(load_config().get("openrouter", {}))
    block.pop("policy", None)
    if model_id:
        settings = reader_settings(model_id)
        override = settings.get("quantizations")
        if override is not None:
            if override:
                block["quantizations"] = list(override)
            else:
                block.pop("quantizations", None)
        # A reader may pin specific OpenRouter endpoint(s) by tag (e.g.
        # "amazon-bedrock/global"). `provider_order` maps to OpenRouter's
        # `order`; `allow_fallbacks` defaults False so a pin is HARD — if the
        # pinned endpoint is unavailable the call fails rather than silently
        # routing to an unpinned (and, when the quant floor is lifted,
        # lower-precision) reseller.
        order = settings.get("provider_order")
        if order:
            block["order"] = list(order)
            block["allow_fallbacks"] = bool(settings.get("allow_fallbacks", False))
    return block


def openrouter_policy(tag: str) -> dict[str, Any]:
    """Call parameters for one use (`mint`, `read`, `judge`, `audit`, `capture`).

    Raises on an unknown tag rather than silently falling back to defaults —
    an unnamed policy is how per-tool drift got in."""
    policies = load_config().get("openrouter", {}).get("policy", {})
    if tag not in policies:
        raise KeyError(
            f"unknown openrouter policy {tag!r}; "
            f"known: {', '.join(sorted(policies)) or '(none)'}"
        )
    return dict(policies[tag])


def checkpoint_source(model_id: str) -> str:
    """A reader block's own `checkpoint_source`; else, for a panel reader, the panel
    default ([panel].checkpoint_source); else native."""
    own = reader_settings(model_id).get("checkpoint_source")
    if own:
        return str(own)
    if model_id in panel_models(include_available=True):
        return str(load_config().get("panel", {}).get("checkpoint_source", "native"))
    return "native"


def can_mint_checkpoint(model_id: str) -> bool:
    if checkpoint_source(model_id) == "consensus":
        return False   # built by tools/fact_consensus.py, never minted per reader
    return bool(reader_settings(model_id).get("can_mint_checkpoint", True))


def ensemble_settings(name: str) -> dict[str, Any]:
    try:
        return dict(load_config()["ensembles"][name])
    except KeyError as exc:
        raise ValueError(f"unknown checkpoint ensemble: {name}") from exc


def checkpoint_path(model_id: str, boundary: int) -> Path:
    source = checkpoint_source(model_id)
    filename = f"ck-ch{boundary:03d}.md"
    if source == "native":
        return REVIEWS_ROOT / model_id / "checkpoints" / filename
    if source.startswith("ensemble:"):
        name = source.split(":", 1)[1]
        return REVIEWS_ROOT / "checkpoint-ensembles" / name / "checkpoints" / filename
    if source == "consensus":
        # The slot-consensus memory (author ruling 2026-11-02): audited facts + agreed
        # readings, written deterministically by tools/fact_consensus.py.
        return REVIEWS_ROOT / "fact-consensus" / f"ck-ch{boundary:03d}.reader.md"
    raise ValueError(f"unsupported checkpoint source for {model_id}: {source}")


def checkpoint_manifest_path(model_id: str, boundary: int) -> Path | None:
    source = checkpoint_source(model_id)
    if not source.startswith("ensemble:"):
        return None
    name = source.split(":", 1)[1]
    return (
        REVIEWS_ROOT
        / "checkpoint-ensembles"
        / name
        / "manifests"
        / f"ck-ch{boundary:03d}.json"
    )


def checkpoint_provenance(model_id: str, boundary: int) -> str:
    source = checkpoint_source(model_id)
    if source == "native":
        return f"ck-ch{boundary:03d}"
    if source == "consensus":
        p = checkpoint_path(model_id, boundary)
        digest = hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else "missing"
        return f"consensus ck-ch{boundary:03d}@{digest[:12]}"

    name = source.split(":", 1)[1]
    manifest_path = checkpoint_manifest_path(model_id, boundary)
    if manifest_path is None or not manifest_path.exists():
        return f"ensemble {name} ck-ch{boundary:03d}@missing"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    digest = manifest.get("ensemble_sha256")
    if not digest:
        digest = hashlib.sha256(checkpoint_path(model_id, boundary).read_bytes()).hexdigest()
    return f"ensemble {name} ck-ch{boundary:03d}@{digest[:12]}"


if __name__ == "__main__":  # `tools/cold_read_config.py` — print the live rosters
    print("cold-read panel :", ", ".join(panel_models()))
    print("  fast probe    :", ", ".join(panel_models(fast=True)))
    print("  on demand     :", ", ".join(panel_available()))
    print("  retired       :", ", ".join(panel_retired()))
    print("capture roster  :", ", ".join(capture_models()))
    print("  default lanes :", ", ".join(f"{m}:{p}" for m, p in capture_default_lanes()))
    print("  on demand     :", ", ".join(capture_available()))
    print("  retired       :", ", ".join(capture_retired()))
    print("openrouter map  :", ", ".join(f"{k}={v}" for k, v in openrouter_models().items()))
