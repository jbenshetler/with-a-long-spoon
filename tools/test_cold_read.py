"""Focused unit tests for Codex subscription cold-reader authentication."""
from __future__ import annotations

import hashlib
import json
import os
import importlib
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))


class _UsageTotal:
    input_tokens = 11
    output_tokens = 17
    reasoning_output_tokens = 3
    total_tokens = 28
    cached_input_tokens = 2


class _Result:
    final_response = "### Reader reaction\n\nFine\n\n### Carry-forward state\n\nRemembered"
    id = "turn-1"
    error = None
    status = "completed"
    duration_ms = 25
    usage = types.SimpleNamespace(total=_UsageTotal())


class _Thread:
    def __init__(self, calls):
        self.calls = calls

    def run(self, prompt, **kwargs):
        self.calls.append(("run", prompt, kwargs))
        return _Result()


class _Codex:
    last = None

    def __init__(self, config=None):
        self.config = config
        self.calls = []
        self.closed = False
        _Codex.last = self

    def thread_start(self, **kwargs):
        self.calls.append(("thread_start", kwargs))
        return _Thread(self.calls)

    def account(self, *, refresh_token=False):
        return types.SimpleNamespace(account=object(), requires_openai_auth=False)

    def close(self):
        self.closed = True


import cold_read_batch
import contextlib


@contextlib.contextmanager
def healthy_seam(bundle, vol1_len=50):
    """Mock a Volume One whose end coincides with the recorded seam.

    The live seam is deliberately stale — ck-ch050 covers through
    `not-enough` while Volume One now ends at `nothing-underneath` (author
    deferred the cutover 2026-09-17). Exactly one test owns that fact
    (`test_live_seam_is_currently_stale_and_fails_closed`); tests of packet
    assembly and argument construction mock a healthy seam so they fail only
    for their own reasons."""
    vol1 = [f"vol1-{n}" for n in range(vol1_len)]
    seed = vol1[-1]
    with patch.object(bundle, "reader_slugs",
                      return_value=vol1 + [f"vol2-{n}" for n in range(10)]), \
         patch.object(bundle.volume_scenes, "volume_last_slug", return_value=seed), \
         patch.object(bundle.volume_scenes, "volume_of",
                      side_effect=lambda s: 1 if s.startswith("vol1-") else 2), \
         patch.object(bundle.volume_scenes, "chapter_number",
                      side_effect=lambda s: vol1.index(s) + 1), \
         patch.dict(bundle.CHECKPOINT_SEEDS, {60: seed}, clear=True):
        yield


class _Sandbox:
    read_only = "read-only"

class _Responses:
    def create(self, **kwargs):
        self.kwargs = kwargs
        usage = types.SimpleNamespace(
            input_tokens=10,
            output_tokens=20,
            total_tokens=30,
            output_tokens_details=None,
        )
        return types.SimpleNamespace(
            output_text="### Reader reaction\n\nFine\n\n### Carry-forward state\n\nRemembered",
            usage=usage,
            status="completed",
            id="response-1",
        )




class _ChatCompletions:
    def create(self, **kwargs):
        self.kwargs = kwargs
        usage = types.SimpleNamespace(prompt_tokens=10, completion_tokens=20, total_tokens=30)
        choice = types.SimpleNamespace(
            message=types.SimpleNamespace(content="### Reader reaction\n\nFine\n\n### Carry-forward state\n\nRemembered"),
            finish_reason="stop",
        )
        return types.SimpleNamespace(id="chat-1", usage=usage, choices=[choice])


class _Chat:
    def __init__(self):
        self.completions = _ChatCompletions()
class _OpenAI:
    last = None

    def __init__(self, **kwargs):
        self.kwargs = kwargs
        self.responses = _Responses()
        self.chat = _Chat()
        _OpenAI.last = self


class CodexAdapterTests(unittest.TestCase):
    def setUp(self):
        self.module = importlib.import_module("cold_read")

    def test_subscription_adapter_isolated_and_reports_unknown_cost(self):
        fake_sdk = types.SimpleNamespace(
            Codex=_Codex, Sandbox=_Sandbox, CodexConfig=lambda **kw: kw
        )
        # Force the bundled-binary branch: with a codex on PATH the adapter
        # would shell out to `codex --version`, making the test machine-dependent.
        with patch.dict(sys.modules, {"openai_codex": fake_sdk}), \
                patch.dict(os.environ, {"CODEX_BIN": "bundled"}):
            agent_fn, close = self.module.make_codex_agent_fn(
                system_prompt="blind-reader instructions",
                effort="low",
            )
            result = agent_fn(prompt="chapter text", model="codex-model", label="label")
            thread_call = _Codex.last.calls[0]
            run_call = _Codex.last.calls[1]

            self.assertEqual(thread_call[0], "thread_start")
            self.assertEqual(thread_call[1]["developer_instructions"], "blind-reader instructions")
            self.assertEqual(thread_call[1]["sandbox"], _Sandbox.read_only)
            self.assertNotEqual(Path(thread_call[1]["cwd"]).resolve(), self.module.REPO)
            self.assertEqual(run_call[2]["sandbox"], _Sandbox.read_only)
            self.assertEqual(result["output"], _Result.final_response)
            self.assertIsNone(result["usage"]["cost"])
            self.assertEqual(result["usage"]["totalTokens"], 28)
            close()
            self.assertTrue(_Codex.last.closed)

    def test_retention_does_not_require_unintroduced_principals(self):
        principals = {"cassie": ["cassie"], "vee's mother": ["vee's mother"]}
        self.assertEqual(
            cold_read_batch.check_retention("", "### Who's who\n\n- **Pace**", principals),
            [],
        )
        self.assertEqual(
            cold_read_batch.check_retention("Cassie", "### Who's who\n\n- **Pace**", principals),
            ["dropped PRINCIPAL: cassie"],
        )

    def test_openrouter_uses_compatible_endpoint_and_token_cap(self):
        fake_openai = types.SimpleNamespace(OpenAI=_OpenAI)
        with patch.dict(sys.modules, {"openai": fake_openai}):
            agent_fn = self.module.make_openrouter_agent_fn(
                system_prompt="blind-reader instructions",
                policy="read",
                effort="none",
                timeout=30,
                max_output_tokens=4000,
                api_key="router-token",
            )
            result = agent_fn(prompt="chapter text", model="anthropic/claude-sonnet-4", label="label")
            self.assertEqual(_OpenAI.last.kwargs["base_url"], "https://openrouter.ai/api/v1")
            self.assertEqual(_OpenAI.last.kwargs["api_key"], "router-token")
            self.assertEqual(_OpenAI.last.chat.completions.kwargs["max_tokens"], 4000)
            self.assertIsNone(result["usage"]["cost"])

    def test_openrouter_always_sends_provider_routing_policy(self):
        """The fp4 guard must ride on every call — see ensemble-config [openrouter]."""
        fake_openai = types.SimpleNamespace(OpenAI=_OpenAI)
        with patch.dict(sys.modules, {"openai": fake_openai}):
            agent_fn = self.module.make_openrouter_agent_fn(
                system_prompt="s", policy="read", api_key="k",
            )
            agent_fn(prompt="p", model="z-ai/glm-5.3", label="l")
            provider = _OpenAI.last.chat.completions.kwargs["extra_body"]["provider"]
            self.assertIn("fp8", provider["quantizations"])
            self.assertNotIn("fp4", provider["quantizations"])
            self.assertTrue(provider["require_parameters"])

    def test_quantization_filter_is_overridable_per_reader(self):
        """First-party models have no reseller risk and publish no quantization.

        Gemini's six endpoints are all Google and all report `unknown`, so the
        open-weight floor would leave zero endpoints and fail every call."""
        import cold_read_config
        floor = cold_read_config.openrouter_routing()
        self.assertIn("fp8", floor["quantizations"])
        # open-weight reader keeps the floor
        self.assertIn("fp8", cold_read_config.openrouter_routing("z-ai/glm-5.3")["quantizations"])
        # first-party reader opts out entirely, but keeps the rest of the floor
        gemini = cold_read_config.openrouter_routing("google/gemini-3.8-flash")
        self.assertNotIn("quantizations", gemini)
        self.assertTrue(gemini["require_parameters"])

    def test_openrouter_enforces_deadline_python_side(self):
        """The SDK timeout is per-socket-op and a slow provider can outlive it."""
        class _Hang:
            def create(self, **kwargs):
                import time as _t
                _t.sleep(30)

        class _HangOpenAI:
            def __init__(self, **kwargs):
                self.chat = types.SimpleNamespace(completions=_Hang())

        fake_openai = types.SimpleNamespace(OpenAI=_HangOpenAI)
        with patch.dict(sys.modules, {"openai": fake_openai}):
            agent_fn = self.module.make_openrouter_agent_fn(
                system_prompt="s", policy="read", api_key="k", timeout=0.4,
            )
            with self.assertRaisesRegex(RuntimeError, "exceeded its 0.4s deadline"):
                agent_fn(prompt="p", model="m", label="lbl")

    def test_openrouter_policy_supplies_per_use_token_cap(self):
        """mint and read are different call shapes and must not share a cap."""
        import cold_read_config
        self.assertEqual(cold_read_config.openrouter_policy("mint")["max_output_tokens"], 80000)
        self.assertEqual(cold_read_config.openrouter_policy("read")["max_output_tokens"], 18000)
        with self.assertRaisesRegex(KeyError, "unknown openrouter policy"):
            cold_read_config.openrouter_policy("nope")

    def test_provider_completion_rejects_truncation_signals(self):
        grounded = importlib.import_module("cold_read_grounded")
        grounded.validate_provider_completion({"finishReason": "stop", "incomplete": False})
        grounded.validate_provider_completion({})
        with self.assertRaisesRegex(RuntimeError, "finish reason"):
            grounded.validate_provider_completion({"finishReason": "length"})
        with self.assertRaisesRegex(RuntimeError, "incomplete"):
            grounded.validate_provider_completion(
                {"finishReason": "stop", "incomplete": True}
            )




class DonorMemoryTests(unittest.TestCase):
    def setUp(self):
        self.config = importlib.import_module("cold_read_config")
        self.grounded = importlib.import_module("cold_read_grounded")

    def test_donor_reader_resolves_ensemble_and_cannot_mint(self):
        path = self.config.checkpoint_path("qwen3.8-max-0902", 50)
        self.assertEqual(
            path.relative_to(self.config.REPO).as_posix(),
            "reviews/cold-read/checkpoint-ensembles/core/checkpoints/ck-ch050.md",
        )
        self.assertFalse(self.config.can_mint_checkpoint("qwen3.8-max-0902"))
        self.assertFalse(self.config.can_mint_checkpoint("qwen/qwen3.8-max-0902"))
        # The manifest lives in the sandbox, not the repo: the live ensemble
        # tree is rebuilt as the book is renumbered.
        with tempfile.TemporaryDirectory() as td:
            manifest = Path(td) / "ck-ch050.json"
            manifest.write_text(json.dumps({"ensemble_sha256": "ab" * 32}), encoding="utf-8")
            with patch.object(self.config, "checkpoint_manifest_path", return_value=manifest):
                self.assertRegex(
                    self.grounded.memory_line("qwen3.8-max-0902", 59, 50),
                    r"ensemble core ck-ch050@[0-9a-f]{12} \+ raw ch051\.\.ch058",
                )

    def test_donor_resume_requires_current_memory_header(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "review.md"
            expected = self.grounded.memory_line("qwen3.8-max-0902", 59, 50)
            path.write_text(
                f"# Cold read\\n\\n*scene: x · model: q · memory: {expected} · reader-protocol: v3*\\n\\n"
                "## Reader reaction\\n\\nBody\\n",
                encoding="utf-8",
            )
            self.assertTrue(
                self.grounded.review_memory_is_current("qwen3.8-max-0902", 59, 50, path)
            )
            path.write_text(path.read_text().replace(expected, "donor claude-fable-5 ck-ch050"))
            self.assertFalse(
                self.grounded.review_memory_is_current("qwen3.8-max-0902", 59, 50, path)
            )

    def test_stale_donor_checkpoint_rejected_when_loaded(self):
        ensemble = importlib.import_module("checkpoint_ensemble")
        with tempfile.TemporaryDirectory() as td:
            checkpoint = Path(td) / "ck-ch050.md"
            checkpoint.write_text("# Checkpoint\n\n---\n\nBody\n", encoding="utf-8")
            with patch.object(
                self.config, "checkpoint_path", return_value=checkpoint
            ), patch.object(
                ensemble, "check", side_effect=SystemExit("ensemble check failed")
            ):
                with self.assertRaisesRegex(SystemExit, "ensemble check failed"):
                    self.grounded.load_checkpoint("qwen3.8-max-0902", 50)

    def test_check_mode_rejects_stale_donor_before_reader_launch(self):
        cold_read = importlib.import_module("cold_read")
        with tempfile.TemporaryDirectory() as td:
            checkpoint = Path(td) / "ck-ch050.md"
            checkpoint.write_text("# stale\n", encoding="utf-8")
            argv = [
                "cold_read_grounded.py",
                "--model",
                "qwen/qwen3.8-max-0902",
                "--model-id",
                "qwen3.8-max-0902",
                "--from",
                "51",
                "--to",
                "51",
                "--check",
            ]
            with patch.object(sys, "argv", argv), patch.object(
                self.grounded, "checkpoint_path", return_value=checkpoint
            ), patch.object(
                self.grounded,
                "load_checkpoint",
                side_effect=SystemExit("ensemble check failed: stale source"),
            ) as validate, patch.object(
                cold_read, "make_codex_agent_fn"
            ) as launch:
                with self.assertRaisesRegex(SystemExit, "stale source"):
                    self.grounded.main()
        validate.assert_called_once_with("qwen3.8-max-0902", 50)
        launch.assert_not_called()

    def test_checkpoint_packet_uses_cross_volume_reader_bundle(self):
        with tempfile.TemporaryDirectory() as td, \
                healthy_seam(self.grounded.checkpoint_bundle):
            packet_dir = Path(td)
            # The frozen seed lives in the sandbox, not the repo: the live
            # checkpoint tree is reminted as the book is renumbered.
            seed = packet_dir / "ck-ch050.md"
            seed.write_text("# seed\n\n---\n\nseed body\n", encoding="utf-8")
            fingerprints = {
                "source_sha256": "s",
                "bundle_sha256": "b",
                "cleaner_version": 1,
                "extractor_sha256": "e",
            }
            with patch.object(
                self.grounded, "checkpoint_path", return_value=seed,
            ), patch.object(
                self.grounded.checkpoint_bundle,
                "build_reader_bundle",
                return_value="cross-volume bundle",
            ) as build_bundle, patch.object(
                self.grounded.checkpoint_bundle,
                "source_fingerprints",
                return_value=fingerprints,
            ), patch.object(
                self.grounded.checkpoint_bundle,
                "validate_seed_lineage",
                return_value="current",
            ), patch.object(
                self.grounded,
                "_write_chunked_packet",
                return_value=("token", packet_dir, ["part-001"]),
            ):
                self.grounded.emit_bundle_packet(60, "claude-fable-5")
        self.assertEqual(build_bundle.call_count, 2)
        build_bundle.assert_any_call(60)
        build_bundle.assert_any_call(60, start=51)


class CheckpointPolicyTests(unittest.TestCase):
    def setUp(self):
        self.bundle = importlib.import_module("checkpoint_bundle")

    def test_checkpoint_seed_policy_is_explicit(self):
        """First-volume boundaries are raw passes; later seams must be named.

        Uses a boundary resolved from the volume table rather than a literal:
        ch050 was a Volume One boundary until the 2026-09-27 fall split moved
        Volume One's end to `rock` (ch027), and a literal silently stopped
        testing what it named."""
        vs = self.bundle.volume_scenes
        _, vol1_end = vs.volume_bounds(1, drafted_only=True)
        self.assertEqual(self.bundle.checkpoint_plan(vol1_end), (None, 1))
        # A later-volume boundary with no [checkpoint_seeds] entry fails closed.
        # The boundary comes from the volume data file, and the seed table is
        # emptied, so the test holds whatever seams are configured today.
        vol2_start, _ = vs.volume_bounds(2, drafted_only=True)
        with patch.dict(self.bundle.CHECKPOINT_SEEDS, clear=True):
            with self.assertRaisesRegex(ValueError, "no explicit checkpoint seed policy"):
                self.bundle.checkpoint_plan(vol2_start)

    def test_seed_is_keyed_by_slug_and_survives_renumbering(self):
        """The seam is a name, so inserting a chapter must not move it.

        Regression for 2026-09-17: the seam was stored as the number 50 and
        silently stopped meaning 'end of Volume One' when two chapters were
        inserted."""
        vol1 = [f"vol1-{n}" for n in range(52)]
        with patch.object(
            self.bundle, "reader_slugs", return_value=vol1 + [f"vol2-{n}" for n in range(10)]
        ), patch.object(
            self.bundle.volume_scenes, "volume_last_slug", return_value="vol1-51"
        ), patch.object(
            self.bundle.volume_scenes, "volume_of",
            side_effect=lambda s: 1 if s.startswith("vol1-") else 2,
        ), patch.object(
            self.bundle.volume_scenes, "chapter_number",
            side_effect=lambda s: vol1.index(s) + 1,
        ), patch.dict(self.bundle.CHECKPOINT_SEEDS, {60: "vol1-51"}, clear=True):
            # vol1-51 is the 52nd chapter; the seam resolves to 52 with no literal.
            self.assertEqual(self.bundle.checkpoint_plan(60), (52, 53))

    def test_seed_fails_closed_when_the_prior_volume_boundary_moves(self):
        vol1 = [f"vol1-{n}" for n in range(52)]
        with patch.object(
            self.bundle, "reader_slugs", return_value=vol1 + [f"vol2-{n}" for n in range(10)]
        ), patch.object(
            self.bundle.volume_scenes, "volume_last_slug", return_value="vol1-51"
        ), patch.object(
            self.bundle.volume_scenes, "volume_of",
            side_effect=lambda s: 1 if s.startswith("vol1-") else 2,
        ), patch.object(
            self.bundle.volume_scenes, "chapter_number",
            side_effect=lambda s: vol1.index(s) + 1,
        ), patch.dict(self.bundle.CHECKPOINT_SEEDS, {60: "vol1-40"}, clear=True):
            with self.assertRaisesRegex(ValueError, "preceding volume ends at 'vol1-51'"):
                self.bundle.checkpoint_plan(60)

    def test_live_seam_resolves_to_the_prior_volume_end(self):
        """Documents real repo state: a seeded boundary resolves to the last
        drafted chapter of the volume BEFORE it, + 1 (no literal — insertions
        renumber it).

        This said "Volume One's end" until 2026-10-09. The two coincided only
        while the fall was a single volume; splitting it made Volume One end at
        `rock` (ch027) while boundary 60 still correctly seeds from the second
        fall book's end, so the rule had to be stated generally."""
        vs = self.bundle.volume_scenes
        boundary = 60
        vol = vs.volume_of(self.bundle.reader_slugs()[boundary - 1])
        self.assertGreater(vol, 1, "boundary 60 must sit past the first volume")
        seam = vs.chapter_number(vs.volume_last_slug(vol - 1, drafted_only=True))
        self.assertEqual(self.bundle.checkpoint_plan(boundary), (seam, seam + 1))

    def test_checkpoint_metadata_reads_first_and_middle_fields(self):
        raw = (
            "# Checkpoint — through Chapter 50\n\n"
            "*model: gpt-5.6-sol · span: ch001–ch050 · "
            "source-sha256: abc123 · grounded*\n\n---\n\nBody"
        )
        self.assertEqual(
            self.bundle.checkpoint_metadata(raw, "model"), "gpt-5.6-sol"
        )
        self.assertEqual(
            self.bundle.checkpoint_metadata(raw, "source-sha256"), "abc123"
        )

    def test_seed_lineage_validates_boundary_model_and_optional_source(self):
        current = (
            "# Checkpoint — through Chapter 50\n\n"
            "*model: gpt-5.6-sol · source-sha256: current*\n\n---\n\nBody"
        )
        legacy = (
            "# Checkpoint — through Chapter 50\n\n"
            "*model: moonshotai/kimi-k3*\n\n---\n\nBody"
        )
        with patch.object(
            self.bundle, "build_reader_bundle", return_value="bundle"
        ), patch.object(
            self.bundle,
            "source_fingerprints",
            return_value={"source_sha256": "current"},
        ):
            self.assertEqual(
                self.bundle.validate_seed_lineage(
                    current,
                    expected_boundary=50,
                    expected_model="gpt-5.6-sol",
                    extractor_prompt="prompt",
                ),
                "current",
            )
            self.assertEqual(
                self.bundle.validate_seed_lineage(
                    legacy,
                    expected_boundary=50,
                    expected_model="moonshotai/kimi-k3",
                    extractor_prompt="prompt",
                ),
                "unknown",
            )
            with self.assertRaisesRegex(ValueError, "seed model"):
                self.bundle.validate_seed_lineage(
                    current,
                    expected_boundary=50,
                    expected_model="gpt-5.5",
                    extractor_prompt="prompt",
                )


class EnsembleValidationTests(unittest.TestCase):
    def setUp(self):
        self.ensemble = importlib.import_module("checkpoint_ensemble")
        shared = "The checkpoint remembers this exact relationship statement."
        self.sources = [
            {"model_id": "claude-fable-5", "vendor": "anthropic", "body": shared},
            {"model_id": "gpt-5.5", "vendor": "openai", "body": shared},
        ]
        self.claim = {
            "section": "Relationships",
            "type": "state",
            "slot": "relationship:pair:status",
            "text": "Their relationship is current at this boundary.",
            "valid_from": 1,
            "superseded_at": None,
            "support": [
                {"model": "claude-fable-5", "quote": shared},
                {"model": "gpt-5.5", "quote": shared},
            ],
            "scene_evidence": [
                {"slug": "scene", "quote": "They kissed and stayed together."}
            ],
        }

    def test_cross_vendor_quote_backed_claim_passes(self):
        with patch.object(
            self.ensemble, "scene_map", return_value={"scene": "They kissed and stayed together."}
        ):
            ledger = self.ensemble.validate_claims(
                {"claims": [self.claim]}, name="core", boundary=50, sources=self.sources
            )
        self.assertEqual(len(ledger["claims"]), 1)
        self.assertEqual(ledger["claims"][0]["type"], "state")

    def test_same_vendor_quorum_fails(self):
        sources = [dict(source, vendor="anthropic") for source in self.sources]
        with patch.object(
            self.ensemble, "scene_map", return_value={"scene": "They kissed and stayed together."}
        ):
            with self.assertRaisesRegex(ValueError, "cross-vendor"):
                self.ensemble.validate_claims(
                    {"claims": [self.claim]}, name="core", boundary=50, sources=sources
                )

    def test_admission_preserves_prior_ledger_hash(self):
        settings = {
            "quorum": 2,
            "cross_vendor": True,
            "minimum_claims": 1,
            "required_sections": ["Relationships"],
        }
        payload = {"claims": [self.claim], "prior_ledger_sha256": "abc123"}
        with patch.object(
            self.ensemble, "scene_map", return_value={"scene": "They kissed and stayed together."}
        ), patch.object(
            self.ensemble.cold_read_config,
            "ensemble_settings",
            return_value=settings,
        ):
            ledger, rejected, _coverage = self.ensemble.admit_candidate_claims(
                payload, name="core", boundary=50, sources=self.sources
            )
        self.assertEqual(ledger["prior_ledger_sha256"], "abc123")
        self.assertEqual(rejected, [])

    def test_duplicate_temporal_slot_is_rejected(self):
        second = dict(self.claim, text="A conflicting current state.")
        with patch.object(
            self.ensemble, "scene_map", return_value={"scene": "They kissed and stayed together."}
        ):
            with self.assertRaisesRegex(ValueError, "has 2 active claims"):
                self.ensemble.validate_claims(
                    {"claims": [self.claim, second]},
                    name="core",
                    boundary=50,
                    sources=self.sources,
                )

    def test_one_source_entity_requires_narrow_matching_subtype(self):
        entity = dict(
            self.claim,
            section="Who's who",
            type="entity",
            slot="entity:pace:role",
            text="Pace is present in the scene.",
            support=[self.claim["support"][0]],
        )
        with patch.object(
            self.ensemble, "scene_map", return_value={"scene": "They kissed and stayed together."}
        ):
            with self.assertRaisesRegex(ValueError, "one-source entity exception"):
                self.ensemble.validate_claims(
                    {"claims": [entity]}, name="core", boundary=50, sources=self.sources
                )
            entity["entity_subtype"] = "role"
            ledger = self.ensemble.validate_claims(
                {"claims": [entity]}, name="core", boundary=50, sources=self.sources
            )
        self.assertEqual(ledger["claims"][0]["entity_subtype"], "role")

    def test_temporal_merge_replaces_same_slot_and_carries_immutable(self):
        prior = {
            "boundary": 40,
            "claims": [
                {
                    "id": "old-state",
                    "type": "state",
                    "section": "Relationships",
                    "slot": "relationship:pair:status",
                    "text": "The old state.",
                    "valid_from": 40,
                    "superseded_at": None,
                },
                {
                    "id": "event",
                    "type": "event",
                    "section": "Story so far",
                    "slot": "",
                    "text": "An immutable milestone happened.",
                    "valid_from": 10,
                    "superseded_at": None,
                },
            ],
            "history": [],
        }
        current = {
            "boundary": 50,
            "claims": [
                {
                    "id": "new-state",
                    "type": "state",
                    "section": "Relationships",
                    "slot": "relationship:pair:status",
                    "text": "The current state.",
                    "valid_from": 50,
                    "superseded_at": None,
                }
            ],
            "history": [],
        }
        with tempfile.TemporaryDirectory() as td:
            prior_path = Path(td) / "ck-ch040.json"
            prior_path.write_text("{}", encoding="utf-8")
            current["prior_ledger_sha256"] = hashlib.sha256(b"{}").hexdigest()
            with patch.object(self.ensemble, "REPO", Path(td)), patch.object(
                self.ensemble, "previous_ledger", return_value=(prior_path, prior)
            ):
                merged, lineage = self.ensemble.merge_temporal_ledger(
                    current, name="core", boundary=50
                )
        self.assertEqual({claim["id"] for claim in merged["claims"]}, {"new-state", "event"})
        self.assertEqual(merged["history"][0]["superseded_at"], 50)
        self.assertEqual(lineage["boundary"], 40)

    def test_immutable_slot_change_fails_even_when_old_claim_repeats(self):
        old = {
            "id": "old-entity",
            "type": "entity",
            "section": "Who's who",
            "slot": "entity:pace:identity",
            "text": "Pace is Pace.",
            "valid_from": 1,
            "superseded_at": None,
        }
        changed = dict(old, id="changed-entity", text="Pace is somebody else.")
        prior = {"boundary": 40, "claims": [old], "history": []}
        current = {"boundary": 50, "claims": [old, changed], "history": []}
        with tempfile.TemporaryDirectory() as td:
            prior_path = Path(td) / "ck-ch040.json"
            prior_path.write_text("{}", encoding="utf-8")
            current["prior_ledger_sha256"] = hashlib.sha256(b"{}").hexdigest()
            with patch.object(self.ensemble, "REPO", Path(td)), patch.object(
                self.ensemble, "previous_ledger", return_value=(prior_path, prior)
            ):
                with self.assertRaisesRegex(ValueError, "immutable slot"):
                    self.ensemble.merge_temporal_ledger(
                        current, name="core", boundary=50
                    )

    def test_temporal_omission_carries_unresolved_claim(self):
        prior_claim = {
            "id": "old-state",
            "type": "state",
            "section": "Relationships",
            "slot": "relationship:pair:status",
            "text": "The old state.",
            "valid_from": 40,
            "superseded_at": None,
        }
        prior = {"boundary": 40, "claims": [prior_claim], "history": []}
        current = {"boundary": 50, "claims": [], "history": []}
        with tempfile.TemporaryDirectory() as td:
            prior_path = Path(td) / "ck-ch040.json"
            prior_path.write_text("{}", encoding="utf-8")
            current["prior_ledger_sha256"] = hashlib.sha256(b"{}").hexdigest()
            with patch.object(self.ensemble, "REPO", Path(td)), patch.object(
                self.ensemble, "previous_ledger", return_value=(prior_path, prior)
            ):
                merged, _lineage = self.ensemble.merge_temporal_ledger(
                    current, name="core", boundary=50
                )
        self.assertEqual([claim["id"] for claim in merged["claims"]], ["old-state"])
        self.assertEqual(merged["claims"][0]["carried_from_boundary"], 40)
        self.assertEqual(merged["history"], [])

class ChapterDateTests(unittest.TestCase):
    def setUp(self):
        self.dates = importlib.import_module("chapter_dates")

    def test_epub_renders_heading_section_line_and_first_break(self):
        # A chapter with no editorial note: its first rule is a real break.
        epub = importlib.import_module("build_epub")
        text = "# X\n\nFriday prose.\n\n---\n\nSaturday came.\n"
        meta = {"x": '*Fri Jan 22 – Sat Jan 23* · days: Fri Jan 22 | Sat Jan 23 @ "Saturday came" · slug: x'}
        with patch.object(self.dates, "_metadata_lines", return_value=meta), \
                patch.object(self.dates, "_check_anchors"):
            heading, at = self.dates.date_lines("x", text)
        self.assertEqual(heading, "Friday, January 22")
        self.assertEqual(at, {6: "Saturday, January 23"})
        body = epub.scene_body_html(text, at)
        self.assertIn('class="break"', body)
        self.assertLess(body.index('class="break"'), body.index("Saturday, January 23"))
        self.assertIn('<p class="first">Saturday came.</p>', body)

    def test_heading_is_weekday_month_day_with_no_year(self):
        meta = {"x": "*Early fall · Mon Oct 19 · somewhere* · slug: x"}
        with patch.object(self.dates, "_metadata_lines", return_value=meta):
            self.assertEqual(self.dates.heading("x"), "Monday, October 19")

    def test_range_and_january_use_the_next_year(self):
        meta = {"x": "*Thu Dec 31 evening → Fri Jan 1 morning* · slug: x"}
        with patch.object(self.dates, "_metadata_lines", return_value=meta):
            line = self.dates.heading("x")
        self.assertEqual(line, "Thursday, December 31 – Friday, January 1")
        self.assertNotRegex(line, r"\d{4}")

    def test_weekday_mismatch_is_a_canon_error(self):
        meta = {"x": "*Tue Oct 19* · slug: x"}
        with patch.object(self.dates, "_metadata_lines", return_value=meta):
            with self.assertRaises(self.dates.WeekdayMismatch):
                self.dates.heading("x")

    def test_days_field_dates_each_section_and_checks_anchor(self):
        meta = {"x": '*Sat Sep 19 / Fri Sep 25 · days: Sat Sep 19 | Fri Sep 25 @ "Six days" · slug: x'}
        scene = "# X\n\n---\n\nSaturday text.\n\n---\n\nSix days later, it was Friday.\n"
        with tempfile.TemporaryDirectory() as tmp, \
                patch.object(self.dates, "_metadata_lines", return_value=meta), \
                patch.object(self.dates, "SCENES", Path(tmp)):
            (Path(tmp) / "x.md").write_text(scene)
            self.assertEqual(self.dates.heading("x"), "Saturday, September 19")
            body = self.dates.dated_text("x", "Saturday text.\n\n---\n\nSix days later, it was Friday.")
            self.assertIn("---\n\n*Friday, September 25*\n\nSix days later", body)
            (Path(tmp) / "x.md").write_text(scene.replace("Six days later", "A week on"))
            with self.assertRaises(self.dates.AnchorMissing):
                self.dates.section_days("x")

    def test_undated_opening_shows_no_heading_but_dates_later_sections(self):
        meta = {"x": '*Wed Nov 18* · days: Wed Nov 4 (undated) | Wed Nov 18 @ "The library" · slug: x'}
        text = "Panel one.\n\n---\n\nThe library gave them a room."
        with patch.object(self.dates, "_metadata_lines", return_value=meta), \
                patch.object(self.dates, "_check_anchors"):
            self.assertIsNone(self.dates.heading("x"))
            self.assertEqual(self.dates.date_lines("x", text), (None, {4: "Wednesday, November 18"}))
            self.assertIn("---\n\n*Wednesday, November 18*\n\nThe library", self.dates.dated_text("x", text))

    def test_step_backs_list_a_chapter_opening_before_the_latest_day(self):
        meta = {"a": '*Fri Nov 6* · days: Fri Nov 6 | Fri Nov 13 @ "Next" (quiet) · slug: a',
                "b": "*Mon Nov 9* · slug: b",
                "c": "*Mon Nov 16* · slug: c"}
        with patch.object(self.dates, "_metadata_lines", return_value=meta):
            backs = self.dates.step_backs(["a", "b", "c"])
        self.assertEqual([(n, s, p) for n, s, _lo, p, _hi in backs], [(2, "b", "a")])

    def test_approximate_date_is_not_rendered(self):
        meta = {"x": "*~Sat Feb 6* · slug: x"}
        with patch.object(self.dates, "_metadata_lines", return_value=meta):
            with self.assertRaises(self.dates.DateError):
                self.dates.heading("x")


class HarnessParsingTests(unittest.TestCase):
    def test_bold_checkpoint_headings_normalize(self):
        extractor = importlib.import_module("checkpoint_extract")
        text = "**Who's who**\n\nBody\n\n**Relationships**\n\nBody"
        normalized = extractor.normalize_section_headings(
            text, ("Who's who", "Relationships")
        )
        self.assertIn("### Who's who", normalized)
        self.assertIn("### Relationships", normalized)

    def test_checkpoint_heading_normalizes_smart_apostrophe(self):
        extractor = importlib.import_module("checkpoint_extract")
        normalized = extractor.normalize_section_headings(
            "### What I know that they don’t\n\nBody",
            ("What I know that they don't",),
        )
        self.assertIn("### What I know that they don't", normalized)

    def test_truncated_reader_reaction_is_rejected(self):
        grounded = importlib.import_module("cold_read_grounded")
        truncated = (
            "A substantial felt read. " * 20
            + "\n\n**Heat:** 3 — hot\n\n**Romance:** 2 — tender\n"
        )
        with self.assertRaisesRegex(RuntimeError, "missing structured fields"):
            grounded.validate_reaction(truncated)

    def test_complete_reader_reaction_is_accepted(self):
        grounded = importlib.import_module("cold_read_grounded")
        reaction = "A substantial felt read. " * 20
        for label in grounded.REQUIRED_REACTION_LABELS:
            reaction += f"\n\n**{label}:** complete"
        grounded.validate_reaction(reaction)

    def test_checkpoint_plan_uses_one_prior_volume_seed(self):
        bundle = importlib.import_module("checkpoint_bundle")
        with healthy_seam(bundle):
            self.assertEqual(bundle.checkpoint_plan(50), (None, 1))
            self.assertEqual(bundle.checkpoint_plan(60), (50, 51))

    def test_seeded_checkpoint_source_strips_persisted_header(self):
        bundle = importlib.import_module("checkpoint_bundle")
        source = bundle.build_seeded_source(
            "# Checkpoint\n\n*metadata*\n\n---\n\n### Story so far\nOld memory\n",
            50,
            51,
            60,
            "===== CHAPTER 51: Next =====\n\nNew prose\n",
        )
        self.assertIn("PRIOR CHECKPOINT THROUGH CHAPTER 50", source)
        self.assertIn("### Story so far\nOld memory", source)
        self.assertNotIn("*metadata*", source)
        self.assertIn("RAW CURRENT-VOLUME SPAN: CHAPTERS 51 THROUGH 60", source)

    def test_grounded_mint_args_require_frozen_seed_after_volume_one(self):
        grounded = importlib.import_module("cold_read_grounded")
        with healthy_seam(grounded.checkpoint_bundle):
            # A native-memory reader (any id off the panel: panel readers use the
            # consensus memory since 2026-11-02) still mints with the frozen seed.
            args = grounded.checkpoint_extract_args(
                "gpt-5.6-terra", "gpt-5.6-terra", 60
            )
        self.assertEqual(args[:6], ["--model", "gpt-5.6-terra", "--from", "51", "--to", "60"])
        self.assertIn("--reader-sequence", args)
        seed_index = args.index("--seed-checkpoint") + 1
        self.assertTrue(args[seed_index].endswith("/gpt-5.6-terra/checkpoints/ck-ch050.md"))

    def test_chronology_consumers_load_exact_active_panel(self):
        html = importlib.import_module("chronology_html")
        qa = importlib.import_module("checkpoint_qa")
        augment = importlib.import_module("chronology_augment")
        # The roster is never restated (author ruling 2026-09-26): the consumers
        # must load exactly what [panel].models says, whatever it says today.
        config = importlib.import_module("cold_read_config")
        expected = set(config.panel_models(include_available=True))
        self.assertTrue(expected, "config panel is empty")
        self.assertEqual(html.PANEL_MODELS, expected)
        self.assertEqual(augment.PANEL_MODELS, expected)
        active, _sources = qa._panel_config()
        self.assertEqual(set(active), expected)
        # On-demand readers are discovered; retired ones are not (deepseek-v4-pro-0813
        # retired 2026-12-14).
        self.assertIn("gemini-4-argon", qa.discover_models(None, "read"))
        self.assertNotIn("deepseek-v4-pro-0813", qa.discover_models(None, "read"))
        self.assertNotIn("claude-sonnet-5", qa.discover_models(None, "read"))
        checkpoint_models = qa.discover_models(None, "checkpoint")
        # One shared memory for the whole panel (consensus, 2026-11-02; core retired).
        self.assertEqual(checkpoint_models.count("consensus"), 1)
        self.assertNotIn("ensemble:core", checkpoint_models)
        self.assertNotIn("qwen3.8-max-0902", checkpoint_models)
        self.assertNotIn("deepseek-v4-pro-0813", checkpoint_models)

    def test_matcher_attempt_persists_raw_output_and_usage(self):
        ensemble = importlib.import_module("checkpoint_ensemble")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            with patch.object(ensemble, "paths_for", return_value={"root": root}):
                path = ensemble.persist_matcher_attempt(
                    "core",
                    50,
                    model="gpt-5.6-terra",
                    result={
                        "id": "response-1",
                        "usage": {"totalTokens": 321},
                        "output": "{broken json",
                    },
                )
            payload = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual(payload["raw_output"], "{broken json")
        self.assertEqual(payload["usage"]["totalTokens"], 321)

    def test_prior_ledger_excludes_current_and_future_boundaries(self):
        ensemble = importlib.import_module("checkpoint_ensemble")
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            claims = root / "claims"
            claims.mkdir()
            for boundary in (40, 50, 60):
                (claims / f"ck-ch{boundary:03d}.json").write_text(
                    f'{{"boundary": {boundary}}}', encoding="utf-8"
                )
            with patch.object(ensemble, "paths_for", return_value={"root": root}):
                path, payload = ensemble.previous_ledger("core", 50)
        self.assertEqual(path.name, "ck-ch040.json")
        self.assertEqual(payload["boundary"], 40)
if __name__ == "__main__":
    unittest.main()
