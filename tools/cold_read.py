#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["openai>=1.40", "openai-codex"]
# ///
"""Provider-neutral cold-read harness, built on cold_read_batch.run_batch.

Authentication:
- `api-key`: direct OpenAI Responses API via OPENAI_API_KEY.
- `codex`: ChatGPT subscription via an existing `codex login` session.
- `openrouter`: OpenRouter Responses API via OPENROUTER_API_KEY.

RUN:
  tools/cold_read.py --auth codex --model gpt-5.6-terra --scope the-bench
  OPENAI_API_KEY=... tools/cold_read.py --auth api-key --model gpt-5.5 --scope fall
  OPENROUTER_API_KEY=... tools/cold_read.py --auth openrouter \
    --model anthropic/claude-sonnet-4 --max-output-tokens 4000 --scope the-bench
"""
from __future__ import annotations

import argparse
import concurrent.futures
import os
import re
import sys
import tempfile
import time
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
os.chdir(REPO)  # so scenes/, reviews/, .claude/ resolve regardless of caller's cwd
sys.path.insert(0, str(Path(__file__).resolve().parent))

from cold_read_batch import FALL_SCENES, has_valid_review, run_batch, parse_response  # noqa: E402


# ---------------------------------------------------------------- spend ledger
# Every paid call is appended here as well as printed (author 2026-12-26): the printed
# `cost` lines vanish with the terminal. One JSON line per call, one file per month and
# per machine, so clones never conflict when they merge. Summed by tools/spend.py.
SPEND_DIR = Path(__file__).resolve().parent.parent / "audits" / "spend"


def record_spend(**row) -> None:
    import fcntl
    import json
    import socket
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    row = {"ts": now.isoformat(timespec="seconds"),
           "tool": Path(sys.argv[0]).stem if sys.argv and sys.argv[0] else "?", **row}
    try:
        SPEND_DIR.mkdir(parents=True, exist_ok=True)
        host = socket.gethostname().split(".")[0] or "host"
        path = SPEND_DIR / f"{now:%Y-%m}.{host}.jsonl"
        with open(path, "a", encoding="utf-8") as f:
            fcntl.flock(f, fcntl.LOCK_EX)       # parallel lanes append safely
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            fcntl.flock(f, fcntl.LOCK_UN)
    except OSError as e:                        # a ledger failure must never fail a paid call
        print(f"  spend ledger: not written ({e})", file=sys.stderr, flush=True)

AGENT_DEF = REPO / ".claude/agents/blind-reader.md"
PRICING_TOML = Path(__file__).resolve().parent / "cold_read_pricing.toml"
MODEL_ALIASES = {
    "kimi": "moonshotai/kimi-k3",
}


def load_system_prompt() -> str:
    """The blind-reader agent body (frontmatter stripped) = the reader's whole framing."""
    raw = AGENT_DEF.read_text()
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        if end != -1:
            raw = raw[end + 4 :]
    body = raw.strip()
    if not body:
        raise SystemExit(f"empty system prompt from {AGENT_DEF}")
    return body


COMPACTOR_DEF = REPO / ".claude/agents/blind-compactor.md"
COMPJUDGE_DEF = REPO / ".claude/agents/blind-compaction-judge.md"


def load_agent_prompt(path) -> str:
    raw = Path(path).read_text()
    if raw.startswith("---"):
        end = raw.find("\n---", 3)
        if end != -1:
            raw = raw[end + 4 :]
    body = raw.strip()
    if not body:
        raise SystemExit(f"empty prompt from {path}")
    return body


def build_compactor(compact_fn, judge_fn, model):
    """A same-model compact -> judge -> (retry | fail-open) closure over a carry-forward.

    Shrinks accretive memory (motif trails, principal impressions, older narrative) while
    a same-model judge certifies nothing load-bearing was lost. On judge REJECT it retries
    with the losses named; if it still can't produce an approved compaction it returns the
    ORIGINAL unchanged (fail-open — bloat is recoverable, dropped memory is not).
    """
    def _text(res):
        return parse_response(res.get("output") or res.get("text"))

    def compactor(carry_text, slug):
        note = ""
        for attempt in range(1, 3):
            comp = _text(compact_fn(prompt=carry_text + note, model=model,
                                    label=f"compact_{slug}_{attempt}"))
            if not comp or len(comp) >= len(carry_text):
                note = ("\n\n(Your last attempt was not shorter. Compress motif trails, "
                        "principal impressions, and older narrative harder — but keep every "
                        "state, flag, principal, and 'what I know' entry.)")
                continue
            verdict = _text(judge_fn(
                prompt=f"ORIGINAL:\n\n{carry_text}\n\n----- END ORIGINAL -----\n\n"
                       f"COMPACTED:\n\n{comp}",
                model=model, label=f"compjudge_{slug}_{attempt}"))
            up = verdict.upper()
            if "VERDICT: APPROVE" in up or ("APPROVE" in up and "REJECT" not in up):
                return comp
            note = ("\n\nA previous compaction was REJECTED for losing load-bearing "
                    "memory:\n" + verdict + "\nRedo it, keeping everything named above "
                    "verbatim.")
        return carry_text  # fail-open: bloat beats drift
    return compactor


def load_pricing(model: str, price_in, price_out, max_output_tokens=None) -> dict | None:
    """Pricing for the direct API dollar guard, if known.

    A direct API run without published pricing is permitted only with an
    explicit output-token cap. Codex subscription runs never call this helper.
    """
    table = {}
    if PRICING_TOML.exists():
        table = tomllib.loads(PRICING_TOML.read_text()).get("models", {})
    entry = dict(table.get(model, {}))
    if price_in is not None:
        entry["input"] = price_in
    if price_out is not None:
        entry["output"] = price_out
    if "input" not in entry or "output" not in entry:
        if max_output_tokens:
            return None
        raise SystemExit(
            f"No pricing for '{model}'. Add it to {PRICING_TOML}, pass "
            f"--price-in/--price-out (USD per 1M tokens), or pass "
            f"--max-output-tokens N to cap by tokens instead. Refusing to run uncapped."
        )
    return {"input": float(entry["input"]), "output": float(entry["output"])}


def resolve_scenes(scope: str):
    """'fall' | <slug> | <a>..<b> | <a>.. | ..<b>  (over the Fall manifest).

    'fall' = Volume One only: the manifest appends later-volume scenes (each marked
    with a `volume_start`) so scoped `a..b` runs can reach them, but the bare volume
    name must stop at the Volume One boundary — the first entry after the opening that
    begins a new volume."""
    if scope == "fall":
        out = []
        for i, s in enumerate(FALL_SCENES):
            if i > 0 and "volume_start" in s:
                break
            out.append(s)
        # Defense-in-depth: FALL_SCENES is hand-maintained and can drift. Assert
        # the resolved set exactly matches the chronology-derived Volume One
        # drafted inventory (same slugs, same order) before returning it.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import volume_scenes  # noqa: E402

        got = [s["slug"] for s in out]
        want = volume_scenes.volume_one_slugs(drafted_only=True)
        if got != want:
            extra = [s for s in got if s not in want]
            missing = [s for s in want if s not in got]
            raise SystemExit(
                "fall scope boundary check failed: resolved scene set does not "
                "match the chronology's Volume One drafted inventory "
                f"(tools/volume_scenes.py). extra={extra} missing={missing}"
            )
        return out
    slugs = [s["slug"] for s in FALL_SCENES]
    if ".." in scope:
        a, _, b = scope.partition("..")
        if a and a not in slugs:
            raise SystemExit(f"unknown start slug: {a}")
        if b and b not in slugs:
            raise SystemExit(f"unknown end slug: {b}")
        start = slugs.index(a) if a else 0
        end = slugs.index(b) + 1 if b else len(slugs)
        return FALL_SCENES[start:end]
    for s in FALL_SCENES:
        if s["slug"] == scope:
            return [s]
    raise SystemExit(f"unknown scope/slug: {scope} (use 'fall', a slug, or 'a..b')")


def make_api_agent_fn(*, system_prompt, pricing, effort, budget_usd, timeout,
                      max_output_tokens=None, api_key=None, base_url=None):
    """Return an OpenAI-compatible Responses API adapter with a hard token cap."""
    from openai import OpenAI

    # We own retry policy; SDK retries would bypass batch-level attempt accounting.
    client = OpenAI(
        api_key=api_key,
        base_url=base_url,
        timeout=timeout,
        max_retries=0,
    )
    in_per_tok = pricing["input"] / 1_000_000 if pricing else None
    out_per_tok = pricing["output"] / 1_000_000 if pricing else None

    def agent_fn(*, prompt, model, label):
        # Reserve budget for input (bounded by prompt size); the rest caps output+reasoning.
        if pricing:
            est_input_tokens = (len(system_prompt) + len(prompt)) / 4  # ~4 chars/token
            out_budget = max(budget_usd - est_input_tokens * in_per_tok, budget_usd * 0.5)
            max_out = max(int(out_budget / out_per_tok), 512)
            if max_output_tokens:
                max_out = min(max_out, max_output_tokens)
        else:
            max_out = max_output_tokens

        kwargs = dict(
            model=model,
            instructions=system_prompt,
            input=prompt,
            max_output_tokens=max_out,
            store=False,
        )
        if effort and effort != "none":
            kwargs["reasoning"] = {"effort": effort}
        t0 = time.time()
        resp = client.responses.create(**kwargs)
        duration_ms = (time.time() - t0) * 1000.0

        text = resp.output_text or ""
        u = resp.usage
        in_tok = getattr(u, "input_tokens", 0) or 0
        out_tok = getattr(u, "output_tokens", 0) or 0
        details = getattr(u, "output_tokens_details", None)
        reasoning_tok = (getattr(details, "reasoning_tokens", 0) or 0) if details else 0
        cost = (in_tok * in_per_tok + out_tok * out_per_tok) if pricing else None
        usage = {
            "input": in_tok,
            "output": out_tok,
            "reasoningTokens": reasoning_tok,
            "totalTokens": getattr(u, "total_tokens", 0) or (in_tok + out_tok),
            "cacheRead": 0,
            "cacheWrite": 0,
            "promptTokens": in_tok,
            "nonMessageTokens": 0,
            "cost": cost,
            "duration_ms": duration_ms,
            "turns": 1,
            "max_output_tokens": max_out,
            "incomplete": getattr(resp, "status", None) == "incomplete",
        }
        return {"output": text, "id": getattr(resp, "id", label), "usage": usage}
    return agent_fn

# Prompt-cache breakpoint (2026-12-20). A caller may put this marker in a prompt at the
# end of its stable prefix; the OpenRouter adapter splits there and marks the first part
# with cache_control, so providers that cache only at explicit breakpoints (Gemini via
# OpenRouter, Bedrock models such as ergo) can reuse it on the next call. Every other
# lane strips it with strip_cache_break().
CACHE_BREAK = "\n<<<cache-breakpoint>>>\n"


# Chat-transcript prompts (2026-12-20): a caller may split a prompt into turns with
# TURN_MARK.format(role=...). The OpenRouter adapter sends them as real alternating
# messages, so each call's messages are exactly the previous call's plus two turns —
# the shape an end-of-prompt cache (Bedrock: ergo) can hit. Other lanes flatten them.
TURN_MARK = "\n<<<turn {role}>>>\n"
_TURN_RE = re.compile(r"\n<<<turn (user|assistant)>>>\n")


def strip_cache_break(prompt: str) -> str:
    """Flatten the transport markers for lanes that take a single prompt string."""
    prompt = prompt.replace(CACHE_BREAK, "\n")
    return _TURN_RE.sub(lambda m: ("\n===== WHAT YOU REPLIED THEN =====\n"
                                   if m.group(1) == "assistant" else
                                   "\n===== NEXT =====\n"), prompt)


def prompt_messages(system_prompt: str, prompt: str) -> list[dict]:
    """[system, user, assistant, user, …] from a TURN_MARK-split prompt."""
    msgs = [{"role": "system", "content": system_prompt}]
    pieces = _TURN_RE.split(prompt)
    msgs.append({"role": "user", "content": pieces[0]})
    for role, text in zip(pieces[1::2], pieces[2::2]):
        msgs.append({"role": role, "content": text})
    return msgs


def make_google_agent_fn(*, system_prompt, policy, effort=None, timeout=None,
                         max_output_tokens=None, prices=None):
    """Direct Gemini API adapter (author 2026-12-20): the key is GEMINI_API_KEY from the
    environment. Sends TURN_MARK-split prompts as real alternating turns so Google's
    implicit prompt cache can hit the repeated prefix (via OpenRouter it rarely did).
    Logs the same `cost` line as the OpenRouter adapter; usd is computed from
    `prices` = (in $/M, out $/M) with cached input at 10% of the input rate, and marked
    `usd~` because Google returns no billed cost."""
    import cold_read_config
    from google import genai
    from google.genai import types

    settings = cold_read_config.openrouter_policy(policy)
    timeout = timeout if timeout is not None else settings.get("timeout")
    if max_output_tokens is None:
        max_output_tokens = settings.get("max_output_tokens")
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise SystemExit("GEMINI_API_KEY not set in the environment.")
    client = genai.Client(api_key=key)

    def agent_fn(*, prompt, model, label):
        msgs = prompt_messages(system_prompt, prompt.replace(CACHE_BREAK, "\n"))[1:]
        contents = [types.Content(role="model" if m["role"] == "assistant" else "user",
                                  parts=[types.Part(text=m["content"])]) for m in msgs]
        cfg = types.GenerateContentConfig(
            system_instruction=system_prompt, max_output_tokens=max_output_tokens,
            # None = the model's default thinking (the tested helium setting).
            thinking_config=(types.ThinkingConfig(thinking_level=effort) if effort else None))
        t0 = time.time()
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        fut = pool.submit(lambda: client.models.generate_content(
            model=model, contents=contents, config=cfg))
        try:
            resp = fut.result(timeout=timeout)
        except concurrent.futures.TimeoutError:
            raise RuntimeError(f"google call for {label!r} ({model}) exceeded {timeout}s") from None
        finally:
            pool.shutdown(wait=False, cancel_futures=True)
        um = resp.usage_metadata
        in_tok = um.prompt_token_count or 0
        cached = um.cached_content_token_count or 0
        out_tok = (um.candidates_token_count or 0) + (um.thoughts_token_count or 0)
        reasoning = um.thoughts_token_count or 0
        cand = resp.candidates[0] if resp.candidates else None
        finish = getattr(getattr(cand, "finish_reason", None), "name", None)
        cost = None
        if prices:
            pin, pout = prices
            cost = ((in_tok - cached) * pin + cached * pin * 0.10 + out_tok * pout) / 1e6
        print(f"  cost {label} google/{model} in={in_tok} out={out_tok} reasoning={reasoning} "
              f"cached={cached} cache_write=0 usd~={cost if cost is not None else 'unknown'} "
              f"finish={finish}/direct", file=sys.stderr, flush=True)
        record_spend(label=label, model=f"google/{model}", route="google-direct", input=in_tok,
                     output=out_tok, reasoning=reasoning, cached=cached, cache_write=0,
                     usd=cost, usd_estimated=True, finish=finish)
        return {"output": (resp.text or "").strip(), "id": label,
                "usage": {"input": in_tok, "output": out_tok, "reasoningTokens": reasoning,
                          "cacheRead": cached, "cacheWrite": 0, "cost": cost,
                          "provider": "google-direct", "finishReason": finish,
                          "duration_ms": (time.time() - t0) * 1000.0, "turns": 1}}

    return agent_fn


def make_openrouter_agent_fn(*, system_prompt, api_key, policy,
                             effort=None, timeout=None, max_output_tokens=None):
    """Return an OpenRouter Chat Completions adapter with a mandatory token cap.

    `policy` names a `[openrouter.policy.<tag>]` block in ensemble-config.toml
    and supplies effort/timeout/max_output_tokens; the explicit keywords
    override it so a CLI flag still wins. The provider-routing block from
    `[openrouter]` is applied here, in the one place every caller passes
    through, so no caller can omit it."""
    import cold_read_config

    settings = cold_read_config.openrouter_policy(policy)
    effort = effort if effort is not None else settings.get("effort")
    timeout = timeout if timeout is not None else settings.get("timeout")
    if max_output_tokens is None:
        max_output_tokens = settings.get("max_output_tokens")
    if not max_output_tokens:
        raise ValueError(f"openrouter policy {policy!r} sets no max_output_tokens")

    from openai import OpenAI

    client = OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1",
        timeout=timeout,
        max_retries=0,
    )

    def user_content(prompt):
        if CACHE_BREAK not in prompt:
            return prompt
        head, tail = prompt.split(CACHE_BREAK, 1)
        return [{"type": "text", "text": head, "cache_control": {"type": "ephemeral"}},
                {"type": "text", "text": tail}]

    def agent_fn(*, prompt, model, label):
        kwargs = {
            "model": model,
            "messages": (prompt_messages(system_prompt, prompt) if _TURN_RE.search(prompt)
                         else [{"role": "system", "content": system_prompt},
                               {"role": "user", "content": user_content(prompt)}]),
            "max_tokens": max_output_tokens,
            # Resolved per call: routing policy can be overridden per reader,
            # and the model is only known here.
            "extra_body": {"provider": cold_read_config.openrouter_routing(model),
                           # Ask for the billed cost on every response. The key's
                           # running total posts in delayed batches, so before/after
                           # snapshots cannot split a run by model (2026-10-26).
                           "usage": {"include": True}},
        }
        if effort and effort != "none":
            kwargs["reasoning_effort"] = effort
        # Hard deadline enforced here, not only by the SDK. The client's
        # `timeout=` is a per-socket-operation budget: a provider that keeps
        # dribbling bytes (or holds the stream open) resets it and the call
        # never returns. On 2026-09-17 a kimi-k3 mint ran 45+ minutes against
        # timeout=2400 and had to be killed by hand. The worker thread cannot
        # be killed, so it is abandoned rather than waited on — these run in
        # short-lived processes and the orphan dies with them.
        t0 = time.time()
        pool = concurrent.futures.ThreadPoolExecutor(max_workers=1)
        future = pool.submit(lambda: client.chat.completions.create(**kwargs))
        try:
            response = future.result(timeout=timeout)
        except concurrent.futures.TimeoutError:
            raise RuntimeError(
                f"openrouter call for {label!r} ({model}) exceeded its {timeout}s "
                "deadline; the request was abandoned. Retry, or widen the policy's "
                "`timeout` in ensemble-config.toml if this model needs longer."
            ) from None
        finally:
            pool.shutdown(wait=False, cancel_futures=True)
        duration_ms = (time.time() - t0) * 1000.0
        usage = response.usage
        in_tok = getattr(usage, "prompt_tokens", 0) or 0
        out_tok = getattr(usage, "completion_tokens", 0) or 0
        details = getattr(usage, "completion_tokens_details", None)
        reasoning_tok = (getattr(details, "reasoning_tokens", 0) or 0) if details else 0
        # Prompt-cache accounting (2026-12-20): how much of the input the provider billed
        # at its cached rate, and how much it wrote to cache.
        pdet = getattr(usage, "prompt_tokens_details", None)
        cached_tok = (getattr(pdet, "cached_tokens", 0) or 0) if pdet else 0
        cache_write_tok = (getattr(pdet, "cache_write_tokens", 0) or 0) if pdet else 0
        finish_reason = getattr(response.choices[0], "finish_reason", None)
        # The provider's own reason (Google: STOP, MAX_TOKENS, SAFETY, PROHIBITED_CONTENT…).
        # argon's mid-sentence truncations (5 on file) came back with zero usage and no
        # record of why; log it so the next one says whether a filter fired.
        native_finish = (getattr(response.choices[0], "model_extra", None) or {}).get(
            "native_finish_reason")
        text = (response.choices[0].message.content or "").strip()
        cost = getattr(usage, "cost", None)
        if cost is None:
            cost = (getattr(usage, "model_extra", None) or {}).get("cost")
        # One line per paid call, on stderr so it lands in the run log beside the
        # gate it paid for: `grep '^  cost ' <log>` sums a run by model.
        print(f"  cost {label} {model} in={in_tok} out={out_tok} reasoning={reasoning_tok} "
              f"cached={cached_tok} cache_write={cache_write_tok} "
              f"usd={cost if cost is not None else 'unknown'} "
              f"finish={finish_reason}/{native_finish}", file=sys.stderr, flush=True)
        record_spend(label=label, model=model, route="openrouter", input=in_tok, output=out_tok,
                     reasoning=reasoning_tok, cached=cached_tok, cache_write=cache_write_tok,
                     usd=cost, usd_estimated=False, finish=f"{finish_reason}/{native_finish}")
        return {
            "output": text,
            "id": getattr(response, "id", None) or label,
            "usage": {
                "input": in_tok,
                "output": out_tok,
                "reasoningTokens": reasoning_tok,
                "totalTokens": getattr(usage, "total_tokens", 0) or (in_tok + out_tok),
                "cacheRead": cached_tok,
                "cacheWrite": cache_write_tok,
                "promptTokens": in_tok,
                "nonMessageTokens": 0,
                "cost": cost,
                "provider": getattr(response, "provider", None),
                "finishReason": finish_reason,
                "duration_ms": duration_ms,
                "turns": 1,
                "max_output_tokens": max_output_tokens,
                "incomplete": (
                    finish_reason == "length"
                    and "Carry-forward state" not in text
                ),
            },
        }
    return agent_fn


CODEX_TURN_CHARS = 940_000   # under the app-server's 1,048,576-character turn cap, with room
                             # for the part header


def split_for_codex(prompt: str, limit: int = CODEX_TURN_CHARS) -> list[str]:
    """Split at paragraph breaks into parts of at most `limit` characters (a single
    paragraph longer than that is cut hard). One part when the prompt fits."""
    if len(prompt) <= limit:
        return [prompt]
    parts, cur = [], ""
    for para in prompt.split("\n\n"):
        piece = para if not cur else "\n\n" + para
        if len(cur) + len(piece) <= limit:
            cur += piece
            continue
        if cur:
            parts.append(cur)
        while len(para) > limit:
            parts.append(para[:limit])
            para = para[limit:]
        cur = para
    if cur:
        parts.append(cur)
    return parts


def make_codex_agent_fn(*, system_prompt, effort):
    """Return a subscription-backed agent function and its resource cleanup.

    The official Codex CLI owns credential persistence, refresh, and
    subscription quota enforcement. An empty cwd plus a read-only sandbox
    protects the blind-reader boundary even though the harness runs from the
    novel repository.
    """
    from openai_codex import Codex, Sandbox

    # The SDK pins its own bundled codex binary, whose model allowlist lags the
    # installed CLI: the bundled runtime rejects a model the installed CLI accepts
    # on the same ChatGPT account, with a 400 that reads as the MODEL's fault
    # ("requires a newer version of Codex"). That has now cost this project two
    # models -- gpt-6-sol in 2026-09, and gpt-6-astra on 2026-10-09, which was
    # retired as "a one-day trial" on evidence that may have been a runtime
    # rejection rather than a reading. So the installed CLI is now preferred
    # AUTOMATICALLY and the resolved binary is announced; relying on whoever
    # remembers to export CODEX_BIN is what made the failure invisible.
    # CODEX_BIN still wins when set, and CODEX_BIN=bundled forces the SDK default.
    import os as _os
    import shutil as _shutil
    import subprocess as _sp

    _bin = _os.environ.get("CODEX_BIN")
    _source = "CODEX_BIN"
    if not _bin:
        _bin, _source = _shutil.which("codex"), "PATH"
    if _bin == "bundled":
        _bin, _source = None, "forced bundled"

    if _bin:
        try:
            _ver = _sp.run([_bin, "--version"], capture_output=True, text=True,
                           timeout=15).stdout.strip() or "version unknown"
        except (OSError, _sp.SubprocessError):
            _ver = "version unknown"
        print(f"[codex] {_bin} ({_ver}) via {_source}", file=sys.stderr)
        from openai_codex import CodexConfig
        codex = Codex(CodexConfig(codex_bin=_bin))
    else:
        print("[codex] WARNING: using the SDK's bundled binary -- no codex on PATH"
              " and CODEX_BIN unset. Its model allowlist lags the released CLI, so a"
              " newer model may fail with a 400 that blames the model.",
              file=sys.stderr)
        codex = Codex()
    workdir = tempfile.TemporaryDirectory(prefix="cold-reader-codex-")
    account = codex.account(refresh_token=True)
    if not getattr(account, "account", None):
        codex.close()
        workdir.cleanup()
        raise SystemExit("No reusable Codex OAuth session. Run `codex login` first.")

    def agent_fn(*, prompt, model, label):
        thread = codex.thread_start(
            cwd=workdir.name,
            developer_instructions=system_prompt,
            model=model,
            sandbox=Sandbox.read_only,
        )
        t0 = time.time()
        # The codex app-server caps ONE turn's input at 1,048,576 characters
        # (MAX_USER_INPUT_TEXT_CHARS = 1 << 20; openai/codex#20742, open), far below
        # the model's ~1M-token window. Over the cap, the prompt goes in as several
        # turns of one thread -- the split OpenAI's own codex-security uses -- so the
        # model still holds the whole text in one context. Earlier parts ask only for
        # "OK"; the last part carries the actual request.
        parts = split_for_codex(prompt)
        pre_usage = []
        for i, part in enumerate(parts[:-1], start=1):
            ack = thread.run(
                f"[Part {i} of {len(parts)} of the material for the task. Read it and "
                f"reply only: OK]\n\n{part}",
                cwd=workdir.name, effort="low", model=model, sandbox=Sandbox.read_only,
            )
            if ack.error:
                raise RuntimeError(f"Codex turn failed (part {i}/{len(parts)}): {ack.error}")
            pre_usage.append(getattr(ack, "usage", None))
        last = parts[-1] if len(parts) == 1 else (
            f"[Part {len(parts)} of {len(parts)}: the last of the material, then the task]"
            f"\n\n{parts[-1]}")
        result = thread.run(
            last,
            cwd=workdir.name,
            effort=None if effort == "none" else effort,
            model=model,
            sandbox=Sandbox.read_only,
        )
        duration_ms = (time.time() - t0) * 1000.0
        if result.error:
            raise RuntimeError(f"Codex turn failed: {result.error}")
        if len(parts) > 1:
            print(f"[codex] {label}: sent in {len(parts)} turns ({len(prompt):,} chars)",
                  file=sys.stderr)
        text = result.final_response or ""
        token_usage = getattr(result, "usage", None)
        total = getattr(token_usage, "total", token_usage)
        in_tok = getattr(total, "input_tokens", 0) or 0
        out_tok = getattr(total, "output_tokens", 0) or 0
        reasoning_tok = getattr(total, "reasoning_output_tokens", 0) or 0
        total_tok = getattr(total, "total_tokens", 0) or (in_tok + out_tok)
        usage = {
            "input": in_tok,
            "output": out_tok,
            "reasoningTokens": reasoning_tok,
            "totalTokens": total_tok,
            "cacheRead": getattr(total, "cached_input_tokens", 0) or 0,
            "max_output_tokens": None,
            "promptTokens": in_tok,
            "nonMessageTokens": 0,
            "cost": None,
            "duration_ms": getattr(result, "duration_ms", None) or duration_ms,
            "turns": len(parts),
            "incomplete": getattr(result, "status", None) == "incomplete",
        }
        return {"output": text, "id": getattr(result, "id", None) or label, "usage": usage}

    def close():
        try:
            codex.close()
        finally:
            workdir.cleanup()

    return agent_fn, close


def main():
    ap = argparse.ArgumentParser(description="Provider-neutral cold-read harness.")
    ap.add_argument(
        "--auth",
        choices=["api-key", "codex", "openrouter"],
        default="api-key",
        help="authentication backend (default: api-key)",
    )
    ap.add_argument("--model", required=True, help="model id accepted by the selected backend")
    ap.add_argument("--model-id", default=None, help="output dir under reviews/cold-read/ (default: --model)")
    ap.add_argument("--scope", default="fall", help="'fall' | <slug> | <a>..<b> | <a>.. | ..<b>")
    ap.add_argument(
        "--budget-usd",
        type=float,
        default=None,
        help="hard per-scene API budget (default: $2.00 in --auth api-key mode)",
    )
    ap.add_argument("--effort", default="low", choices=["none", "minimal", "low", "medium", "high"],
                    help="reasoning effort (default low; high turns the reader into a critic)")
    ap.add_argument("--timeout", type=float, default=600.0, help="per-call direct API request timeout, seconds")
    ap.add_argument("--max-attempts", type=int, default=3,
                    help="attempts per scene (default 3). A retry appends a FORMAT REMINDER, "
                    "which self-heals the occasional missing-section response.")
    ap.add_argument("--fresh", action="store_true", help="regenerate existing reviews (default: resume/skip)")
    ap.add_argument(
        "--legacy-resume",
        action="store_true",
        help="explicitly continue a pre-v2 review chain without injecting the new volume packet",
    )
    ap.add_argument("--price-in", type=float, default=None, help="override API input price (USD/1M tokens)")
    ap.add_argument("--price-out", type=float, default=None, help="override API output price (USD/1M tokens)")
    ap.add_argument("--max-output-tokens", type=int, default=None,
                    help="hard direct/OpenRouter per-call output cap; unsupported by Codex subscription mode.")
    ap.add_argument(
        "--allow-volume-one-rewrite",
        action="store_true",
        help="the new carry-forward spec is now the default for all runs; this flag "
             "opts in to a --fresh run REGENERATING existing (Volume One) reviews under "
             "it. Without it, --fresh refuses if the scope would overwrite any review "
             "already on disk.",
    )
    ap.add_argument(
        "--compaction-threshold", type=int, default=18000,
        help="when a chapter's carry-forward exceeds this many chars, run a same-model "
             "compact->judge pass that shrinks accretive memory while preserving every "
             "load-bearing item (codex auth only; 0 disables).",
    )
    ap.add_argument(
        "--allow-kimi", action="store_true",
        help="permit a Kimi/Moonshot model — smart but slow and expensive; off by default "
             "so it can't run without explicit opt-in.",
    )
    args = ap.parse_args()
    args.model = MODEL_ALIASES.get(args.model, args.model)
    if ("kimi" in args.model.lower() or "moonshot" in args.model.lower()) and not args.allow_kimi:
        raise SystemExit(
            f"Refusing to run '{args.model}' by default: Kimi/Moonshot is slow and expensive. "
            "Pass --allow-kimi to run it deliberately."
        )

    if args.auth == "api-key":
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise SystemExit("OPENAI_API_KEY not set in the environment.")
        budget_usd = args.budget_usd if args.budget_usd is not None else 2.0
        pricing = load_pricing(args.model, args.price_in, args.price_out, args.max_output_tokens)
        base_url = None
    elif args.auth == "openrouter":
        # Closed 2026-09-17. This is the retired chained lane (SPEC.md:12 — it
        # forgets too badly); its archive is frozen under <model-id>/chained/.
        # The branch below is kept policy-correct so the lane can be reopened
        # by deleting this guard, but no new review should be minted here.
        raise SystemExit(
            "--auth openrouter is closed: cold_read.py is the retired chained lane "
            "(SPEC.md). Use the grounded harness (tools/cold_read_grounded.py)."
        )
    else:
        if args.price_in is not None or args.price_out is not None:
            raise SystemExit("--price-in/--price-out apply only to --auth api-key.")
        if args.budget_usd is not None:
            raise SystemExit("--budget-usd applies only to --auth api-key; subscription cost is unavailable.")
        if args.max_output_tokens is not None:
            raise SystemExit(
                "--max-output-tokens is not supported by the Codex SDK; "
                "subscription rate and quota limits are enforced by Codex."
            )
        api_key = None
        base_url = None
        budget_usd = None
        pricing = None

    model_id = args.model_id or args.model
    system_prompt = load_system_prompt()
    scenes = resolve_scenes(args.scope)

    if args.fresh and not args.allow_volume_one_rewrite:
        out_dir = Path("reviews/cold-read") / model_id
        existing = [s["slug"] for s in scenes if has_valid_review(out_dir / f"{s['slug']}.md")]
        if existing:
            raise SystemExit(
                f"refusing: --fresh would regenerate {len(existing)} existing review(s) in "
                f"{out_dir} under the new carry-forward spec. Regenerating Volume One is "
                f"opt-in — pass --allow-volume-one-rewrite to proceed, or drop --fresh to "
                f"resume/skip existing reviews instead."
            )
    closes = []
    compactor = None
    if args.auth == "api-key":
        agent_fn = make_api_agent_fn(
            system_prompt=system_prompt,
            pricing=pricing,
            effort=args.effort,
            budget_usd=budget_usd,
            max_output_tokens=args.max_output_tokens,
            timeout=args.timeout,
            api_key=api_key,
            base_url=base_url,
        )
    elif args.auth == "openrouter":
        agent_fn = make_openrouter_agent_fn(
            system_prompt=system_prompt,
            policy="read",
            effort=args.effort,
            timeout=args.timeout,
            max_output_tokens=args.max_output_tokens,
            api_key=api_key,
        )
    else:
        agent_fn, _close = make_codex_agent_fn(
            system_prompt=system_prompt,
            effort=args.effort,
        )
        closes.append(_close)
        if args.compaction_threshold > 0:
            compact_fn, _cc = make_codex_agent_fn(
                system_prompt=load_agent_prompt(COMPACTOR_DEF), effort=args.effort)
            judge_fn, _cj = make_codex_agent_fn(
                system_prompt=load_agent_prompt(COMPJUDGE_DEF), effort=args.effort)
            closes.extend([_cc, _cj])
            compactor = build_compactor(compact_fn, judge_fn, args.model)

    print(
        f"[cold_read] auth={args.auth} model={args.model} id={model_id} "
        f"scenes={len(scenes)} effort={args.effort} "
        + (
            f"budget=${budget_usd:.2f}/scene "
            + (f"price in=${pricing['input']}/1M out=${pricing['output']}/1M "
               if pricing else f"UNPRICED (token-guarded, cap={args.max_output_tokens}) ")
            if args.auth == "api-key"
            else (
                f"OpenRouter (token-guarded, cap={args.max_output_tokens}, cost=unavailable) "
                if args.auth == "openrouter"
                else "Codex subscription (rate/quota limited by Codex, cost=unavailable) "
            )
        )
        + f"resume={not args.fresh} max_attempts={args.max_attempts}",
        flush=True,
    )
    try:
        run_batch(
            agent_fn=agent_fn,
            model_selector=args.model,
            model_id=model_id,
            scenes=scenes,
            resume=not args.fresh,
            allow_legacy_resume=args.legacy_resume,
            max_attempts=args.max_attempts,
            budget_usd=budget_usd,
            compactor=compactor,
            compaction_threshold=args.compaction_threshold,
            provider_label=(
                "OpenAI API" if args.auth == "api-key"
                else "OpenRouter" if args.auth == "openrouter"
                else "Codex subscription"
            ),
        )
    finally:
        for c in closes:
            if c:
                c()


if __name__ == "__main__":
    main()
