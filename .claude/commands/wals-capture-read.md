---
description: Capture DAG — run persona-conditioned capture/retention readers to a chapter (STOP/CONTINUE gates)
argument-hint: <scene-slug | N> [--models <id,...>] [--lane <model:persona> ...] [--reread]
---

Run the **capture DAG**: persona-conditioned blind readers take the book one
chapter at a time with a hard **STOP/CONTINUE gate** after each. It measures
*capture and retention* — where a target reader would put the book down — not
craft quality. Its sibling `/wals-cold-read` measures how a chapter reads; this
measures whether the reader turns the page.

Each reader = one **persona × one model**, and **persona memory IS the
instrument**: chapter N is read with that reader's OWN carry-forward `ck-ch<B>`
(B = decade boundary below N) + raw prose of B+1..N-1 + chapter N. Every 10
chapters the reader mints its own carry-forward from prior checkpoint + the
decade's raw prose + its own gate notes. Readers never share memory.

Harness: `tools/capture_dag.py`. Contract and results history:
`reviews/capture-panel/SPEC.md`. Output: `reviews/capture-panel/<model>/dag/<persona>/`.

## Personas (`reviews/capture-panel/personas/`)

| Persona | Role | Default |
|---|---|---|
| `romance-graduate` | outgrown spicy romance, won't give up the heat (primary vector) | **yes — the only default** |
| `fsog-refugee` | era 2 (author 2026-12-19): the chosen-ordinary-woman fantasy, intense play as the draw, nose-holding through bad consent, leaves over cruelty as the point; with a blind HOW YOU READ. Era-1 text archived (`personas/archive/fsog-refugee-v2.md`) — on request, per named model | **no** |
| `relationship-first` | **retired 2026-12-19** (author): covered by the era-2 HOW YOU READ paragraphs; text at `personas/archive/relationship-first-v2.md` | **never** |
| `line-editor` | the 2026-09-27 relationship-first text kept whole: the reader who notices a phrase coming back, a feeling explained after it was given, a book deciding for her — on request only, a craft instrument not a tuning target (author ruling 2026-09-28) | **no** |
| `consent-sensitive` | vigilant about predation-romanticizing; the con-misread instrument — **on request** since 2026-09-27: free-sample runs and any run touching the reveal chapters | **no** |
| `romantasy-refugee` | series-literate fae/dragon reader who left over the mate bond; calibration lane for the volume-close test only (2026-09-27) | **no** |
| `poly-romance` | era 2 (2026-12-24): the Kindle Polyamory Romance shopper, why-choose → triads, non-monogamy literate; for testing the poly shelf. Blind brief + research in `personas/drafts/2026-12-24/` | **no** |
| `queer-woman` | on request only — a reader again since 2026-11-29: reads the women first, for inner lives; **not a tuning target** | **no** |
| `queer-sensitivity` | the sensitivity/representation instrument split off from `queer-woman` (2026-11-29): volume mode only, no gates — `capture_panel.py --volume --personas queer-sensitivity` | **no** |
| `dark-romance-control` | the WRONG reader; **retired 2026-09-12** | **never** |

## Lanes — the default set, and naming anything else (author ruling 2026-11-21)

A **lane** is one (model, persona) pair. **The default lanes are the explicit
`[capture].default_lanes` pairs** (author ruling 2026-12-22; supersedes "every
`[capture].models` reader as `default_persona`", which still applies only if that key
is absent). Print them with `tools/cold_read_config.py`; never restate them here.

- **Bare run** (`capture_dag.py --to N`) reads exactly the default lanes.
- **`--models` / `--personas` only narrow** the defaults. A combination landing
  outside them (an on-demand model, or a second persona) is refused.
- **Every other lane is named in full: `--lane MODEL:PERSONA`** (repeatable) —
  on-demand models (`[capture].available`), `fsog-refugee`, `queer-woman` and the
  other on-request personas. Name a lane **only when the author named that model
  (and persona) in this request.** `--lane` alone runs only the named lanes; add
  `--with-defaults` to run them alongside the defaults.
- **Any OpenRouter lane, default or named, needs `--paid-ok`**, passed only when
  the author has authorized paid reads for this run. The tool prints a lane table
  (`default`/`named`, `free`/`PAID`) before it starts.
- A run that writes a gate rebuilds `chronology.html` at the end (every lane on
  disk is embedded); `--no-html` skips it.

**Never pick lanes from what is on disk.** A re-read of a revised chapter is the
default lanes, plus only the `--lane` pairs the author names this time — not every
lane that happens to hold a gate for that chapter (a 2026-11-21 re-read ran four
extra lanes, two of them paid, that way). Never `dark-romance-control`.

**`queer-woman` is deprecated as a tuning target** (same ruling; full rationale in
SPEC). She still *runs* — she is not in `RETIRED_PERSONAS` and naming her does not
error — but only **on request**. **Split (author ruling 2026-11-29):** the
sensitivity and representation function ("is this portrayal defensible") moved to
its own instrument, `queer-sensitivity` (volume mode, no gates; SPEC "Split"), and
`queer-woman` returned to being a reader who reads the women first, for inner
lives. The book was not designed for this reader and tuning it to
delight her would break it for the ones it was. **A missing `queer-woman` lane is
the intended state, not a gap** — never propose a catch-up run to complete her
column, and never treat a low score or an unresolved complaint from her as a
defect on its own.

**`dark-romance-control` is retired from running** (author ruling 2026-09-12).
She was the repel-goal instrument — her STOPs were the success condition — and
she delivered it (opus STOPPED at ch021, sol at ch006). The lanes that didn't
stop then sat permanently behind, making every "catch up to chapter N" scope
cost more than the signal was worth. Do not run her again; she stays in
`ALL_PERSONAS` only so `--assemble` can rebuild the historical record from
gates already on disk.

## `line-editor` — a craft instrument with its own frames (author rulings 2026-09-29/30)

She is **not a capture reader**: her scores never enter `capture_stats`, and she runs
only on request. The harness routes her to her own prompts
(`capture_dag.PERSONA_FRAMES`; `capture_panel` volume mode), contract in SPEC
"`line-editor` reframed":

- **Whole volume, one call (preferred):**
  `tools/capture_panel.py --volume --models <m> --personas line-editor --force`
  → `reviews/capture-panel/<m>/line-editor--volume.md`: per chapter `CHAPTER n`, one
  READ sentence, ≤5 NOTES (exact quote ≤25 words · tag · why); then ACROSS THE
  VOLUME (returning phrases/gestures with every chapter, and gestures that belong to
  one person and turn up in another's hands); then one VERDICT line. Book A ≈110k
  tokens in. `--force` overwrites the previous record; git is the history.
- **Per chapter** (`core-line.md`, ≤8 NOTES, then the usual gate) needs her own
  memory: mints carry a **WHAT I'VE MARKED** section so a flagged tell survives the
  summary. A one-chapter diagnostic may start mid-book with
  `--from N --to N` if the lane holds `ck-ch<B>`; a **borrowed** seed must say so in
  its first line and is never used for a capture reader's real run.
- **Always run the checker afterwards** — `tools/notes_verify.py --gate <gate>` or
  `--volume <record>`, with **`--uptake`**: every quote is verified against its
  chapter (misses are reported, never removed), and each `explains` /
  `told-after-shown` / `editorial` flag is ranked by how many *other* readers quoted a
  six-word run of it. **An interpretive sentence earns its place when it is the
  sentence readers quote** — bring the author only the zero-uptake flags (≥6 readers
  on file; fewer is *unknown*), the verified repeats, and the bleeds.
- Scene shapes are not NOTES. The brunches, the meals, the arrival-drink-bed evening
  are the structure; a note on them is noise, and the persona says so.
- **After a chapter is removed, split, or inserted:** DAG gates are keyed by position,
  so every gate past the seam is stale-by-numbering — the prose-sha report shows them
  as `direct`; warn and proceed as for any lane. A volume record's `CHAPTER n` blocks go
  stale as a whole; re-run the volume read (one call) rather than patching it.

## Models

**The roster lives in one place: `reviews/cold-read/ensemble-config.toml`**
under `[capture].models` (with `retired`), beside the cold-read `[panel]`. Print
it with `tools/cold_read_config.py`. Do not restate the model list here or in
`CLAUDE.md`. `capture_dag.py` enforces it: a model not in `[capture]` is
refused, and one in `[capture].retired` needs `--allow-retired`, which you pass
only when the author has named that model for the run.

Lane is derived from the id: `claude-*` headless on Claude subscription OAuth;
`gpt-*` on codex subscription (`gpt-6-sol` needs `CODEX_BIN`, see its reader
block); any id with a `provider_model` in its reader block is **paid
OpenRouter**.

**Retired models' capture directories are erased, not kept** (author ruling
2026-09-26; `claude-fable-5` and `gpt-6-sol` included). Git history holds the
record. `claude-opus-5` covers the fable slot.

**Token rule (standing):** never launch an OpenRouter model without specific
author authorization. Membership in the roster is **not** that authorization —
it says which models belong in a complete grid, not that any given run may
spend. Ask per run.

## Step 1 — Resolve the target chapter number

`--to N` takes the **reader sequence** number: the chapter's position in
`checkpoint_bundle.reader_slugs()` (Vol 1 drafted, then each later volume, in
chronology order). This is the same source of truth the authoring and grounded
cold-read lanes use.

**It is not `reading_order.py`'s ordinal.** That tool numbers the whole
chronology *including planned* chapters, so the two bases diverge — `grace` is
chronology ordinal 94 but reader chapter **75**. Using the wrong one silently
reads the wrong chapter. Resolve it against the harness's own sequence:

```
python3 -c "import sys; sys.path.insert(0,'tools'); import capture_dag as d; \
  s=d.slugs(); print(s.index('<slug>')+1, 'boundary', d.boundary(s.index('<slug>')+1))"
```

The chapter must be `Draft complete` in the chronology.

## Step 2 — Survey reader state before promising a scope

Readers are usually at *different* chapters, and a STOP is permanent. Always
count the actual deficit first — "re-read one chapter" is rarely one call:

```
for m in <models>; do for p in <personas>; do d=reviews/capture-panel/$m/dag/$p;
  printf '%-16s %-18s last=%-14s cks=%s stopped=%s\n' "$m" "$p" \
    "$(ls $d 2>/dev/null | grep '^gate-ch' | tail -1)" \
    "$(ls $d 2>/dev/null | grep -c '^ck-ch')" \
    "$([ -f $d/STOPPED ] && echo YES || echo no)"; done; done
```

- Missing gates in 1..N **plus** a mint at every decade boundary ≤ N = the call
  count. Reaching a decade chapter mints a carry-forward, so N=70 always adds one.
- A lane with no directory is a read **from chapter 1**. Report that cost before
  running it, never absorb it silently.
- **A `STOPPED` marker ends that reader permanently** — for chapters *after*
  the recorded stop. Chapters at or before it stay readable, so a revised
  chapter can be re-read with `--from N --to N --fresh` without touching the
  marker (author ruling 2026-11-15); a STOP on such a re-read is reported and
  never moves the recorded stop. Never delete one to revive a reader without
  explicit author approval — the stop is data.
- Report the total to the author and get scope confirmed before spending,
  especially on paid lanes.

## Step 3 — Run, one invocation per model

```
tools/reader_batch.py capture --to <N> [--fresh] [--paid-ok]           # default lanes
tools/reader_batch.py capture --lane <model>:<persona> --to <N> [--paid-ok]   # author-named lane
```

**Run batches through `tools/reader_batch.py capture`** (author ruling 2026-11-21).
It takes the same lane flags as `capture_dag.py`, launches one `capture_dag.py
--no-html` child per model in parallel, and rebuilds `chronology.html` **once**
when every child has finished, even if some failed (exit 1 if any did; child logs
under `/tmp/reader-batch/<stamp>/`). Call `capture_dag.py` directly only for a
single model.

**Why one child per model.** `main()` builds
its lane list model-major and feeds it to a
pool of **4 workers**. A single multi-model call therefore serializes the last
model behind every lane of the earlier ones: in a 12-lane run the third model
did not start at all until the long catch-up lanes drained. Per-model
invocations give each model its own pool of 4.

Effort defaults to `low`. The run is **restartable** — existing gates and mints
are skipped, so a killed run loses only its in-flight calls.

## Step 4 — Re-reading a revised chapter

The resume behaviour that makes restarts safe also means **an existing gate
blocks a re-read**. Pass `--fresh` to overwrite it in place:

```
tools/capture_dag.py --models <one-default-model> --to <N> --fresh [--paid-ok]
```

`--fresh` is scoped to the **target chapter only** (`--to N`) — it overwrites
that gate and, when N is a decade boundary, re-mints that carry-forward (correct:
the mint consumes the gate being replaced). It is deliberately not a blanket
refresh; the run's scope is the whole range 1..N, so a bare boolean would
re-read the entire book. Every other chapter still resumes normally.

**Never archive gates or commit as a precondition to a run.** Gates are
committed as a batch after a run and git is the history; the author manages all
commits. Retrieve a prior read with `git show <rev>:<path>` and compare with
`git diff <rev> -- <path>`. Do not create `archive/` copies — they duplicate
history and clutter every persona directory.

**Then, before committing the gates, run `tools/capture_delta.py --chapter <N>`**
(required for every re-read; SPEC rule 3b). With uncommitted gates it compares them with
HEAD. It tests the panel's paired change against a measured null and gives, per metric,
the verdict, the one-sided p-value, the probability the edit improved the chapter, and
the effect in points per lane. Report those four in the read-out, before the reactions.
The harness prints this reminder at the end of every `--fresh` run.

Note the re-read is only a true before/after for readers that
had *already* reached N; for readers caught up from behind it is a first read,
and the difference must be stated in the report. Gates *after* N are now stale
in memory terms — the reader's later checkpoints were minted from the old text.

## Memory v3 — ADOPTED (author ruling 2026-11-02)

`[capture].memory = "grounded"` in `ensemble-config.toml` is the era switch that
`capture_dag.py`, `capture_stats.py` and `capture_delta.py` all read. A run now reads with
the consensus fact memory (`[capture].fact_checkpoint = "consensus"`, audited, facts only),
her reactions verbatim (everything for the current volume, gate blocks for earlier
volumes) and a code-folded LEDGER; no capture mints. Gates go to
`<model>/dag/<persona>/`. The chain-era lanes were removed from the tree at `3b27cd07`
(in git at `f1c719a5`) and v3 moved there from `dag-v3/`; `--memory chain` and
`--borrow-history` are retired. `--memory full` puts the raw book in place of
the fact memory, for pre-pub reads, author-authorized, in `<model>/dag-full/`;
`--show-prompt N` prints the prompt and its size, free. capture_delta's null comes from v3 test-retest pairs only, so it has no
verdict until the v3 baseline and its repeat reads exist. SPEC "Memory v3".

## Step 4a — Staleness: warn and proceed, never re-run the volume

Every run prints a prose-staleness report first, and `--check-stale` runs it alone
(instant, zero tokens):

```
tools/capture_dag.py --to <N> --check-stale        # or --models / --lane to scope it
```

Each gate records a **`prose-sha`** — the hash of the chapter text that reader
actually read. Editing an earlier chapter therefore shows up instead of going
silent, and is classified in **three tiers, which matter very differently**:

| tier | meaning | act on it? |
|---|---|---|
| **direct** | the gate's *own* chapter changed | Only if the edit was substantive. Re-read with `--to <N> --fresh`. |
| **window** | a changed chapter sat in this gate's raw window (B+1…N−1) | Rarely. The reader saw the old text as context, not as subject. |
| **checkpoint** | a changed chapter fed this gate's `ck-ch<B>` mint | **Almost never.** The reader's memory of it is a consolidated summary, which a style edit leaves true. |

**Exception: an edit that ADDS a plot event later chapters refer to** (author ruling
2026-11-01). The summary no longer covers it, so checkpoint-tier staleness is real for any
re-read downstream that names the event. Before re-reading such a chapter, delete the stale
`ck-ch<B>` (and every later `ck-ch*` in that lane up to the target; git keeps them) so the
harness re-mints from current prose. Worked case: Four's morning panel (ch36) was added
2026-10-31; argon fsog-refugee's `ck-ch040` from Oct 28 lacked it, and its ch45 re-read
answered The Usual's reference to "the November morning" with *"We haven't even seen that
morning yet!"*

**The tiers exist to stop a style edit from looking like a catastrophe.** Cutting
a beat from chapter 2 marks well over a thousand downstream gates as touched —
but nearly all are `checkpoint`-tier, i.e. noise. Without the tiering the only
available reading is "everything is stale," and the only available response is a
ruinously expensive full re-run. **Warn, judge, proceed.**

**The run never blocks on staleness.** There is no flag to make it block; that is
deliberate.

**Gates written before this tracking existed report as `unverifiable`,** once per
run, not as stale. They are not re-read automatically and should not be.

## Step 5 — Read out and report

For a **re-read of a revised chapter**, run `tools/capture_delta.py --chapter <N>` first: it tests the panel's paired change against a measured, baseline-conditioned null from git (SPEC rule 3b) and says whether the edit moved the panel. For a reading of the volume, run `tools/capture_stats.py` (`--chapters A-B` to zoom, `--persona`/`--model` to
scope) and follow its discipline:

1. **Raw CAPTURE is not comparable across lanes** — measured lane offset on
   identical prose (~2.1 points) exceeds any chapter effect. Compare a reader
   only against her own mean.
2. A breather with ALMOST-STOPPED *none* is healthy. CAPTURE measures pull, not quality.
3. **The actionable unit is the RUN, not the chapter.** Readers name run length
   as their limit; flag stretches, not single dips.
4. Where gates carry NEXT, the split is the signal: low CAPTURE + high NEXT is a
   working breather; low + low is a stall.

For a complaint attached to a **high** score — the more common case — follow
SPEC "Reading a complaint against a high score": classify first (appetite =
receipt, never fix; craft = actionable at any score; trust = top priority;
self-disqualifying = noise), weight by cross-**model** convergence rather than by
the attached score, and correct for the ~2.1-point lane offset, so sol
complaining at all outranks opus complaining. An ALMOST-STOPPED at a 9 or 10 is
the most valuable datum the instrument produces.

**Capture silence is not craft clearance.** The scores are capture data; the
complaints are craft findings in a capture wrapper, and belong to the cold-read
lane's standards. A persona's silence never clears a beat — `consent-sensitive`
never flagged Grace's un-asked penetration in either version, while sol's *cold*
read caught it and drove the revision. A chapter this panel loves may still be
owed a `/wals-cold-read`, and a revision made off a cold-read flag is verified
there, not here.

Report: DECISION/CAPTURE/NEXT per reader, STOPs, and **ALMOST-STOPPED quoted
exactly** — the actionable output even when everyone continues. Single-reader
stops are noise; **convergent ones are findings**. Weight convergence across
*models* as well as personas, and apply the author's standing model-weighting
when reading heat.

Personas are simulations of readers, not readers. Output is candidate signal for
authorial judgment; the ground truth is the human cohort
(`meta-plan-test-readers.md`). Check `meta/meta-triage-<slug>.md` first so
settled criticisms aren't re-litigated. Gates are **reactions, not canon** —
flag, never rewrite prose from them.

`--assemble` builds the `<persona>--volume-dag.md` whole-run record from gates +
mints; it makes no model calls.

Non-destructive: writes only under `reviews/capture-panel/<model>/dag/<persona>/`.
