# Cold read — file & harness contract

The shared spec every harness follows so the same book, read by different models,
produces **drop-in-compatible, directly comparable** files. The Claude tiers
(`claude-opus-*`, `claude-fable-*`, …) are produced by the `/wals-cold-read` command in
this repo (`.claude/commands/wals-cold-read.md`); non-Claude models (`gemini-*`, `gpt-*`,
`grok-*`, …) are produced by an external harness that MUST conform to this spec.

## What a cold read is

A **blind first reader with grounded memory** (author ruling 2026-08-19: the grounded
variant IS the cold-read instrument; the chained variant is retired — it forgets too
badly — and its files are archived under `<model-id>/chained/`). For each drafted
chapter, a model reads *only*: the volume's cover-board title; the volume packet
(jacket copy) at that volume's opening chapter only; a **grounded memory checkpoint**
(`ck-ch<B>`), minted under the bounded consolidation policy below; the **raw clean
prose** of the chapters since that boundary; and the chapter's display title + clean prose.
It has seen no planning material, no future chapters, no author intent.
It returns a **reader reaction** only — there is no carry-forward chain. The
instrument measures whether the book "earns the dark by being light." Full mechanics:
**Grounded read (v3)** below.

## Directory layout

```
reviews/cold-read/
  README.md                     ← human overview (shared)
  SPEC.md                       ← this file (shared)
  ensemble-config.toml          ← authoritative panel, donor, source, and matcher policy
  volume-packets.toml           ← public reader-facing volume copy (jacket)
  checkpoint-ensembles/
    core/
      checkpoints/ck-ch<NNN>.md ← rendered donor memory
      claims/ck-ch<NNN>.json    ← quote-backed claim ledger
      manifests/ck-ch<NNN>.json ← fingerprints and provenance
      conflicts/ck-ch<NNN>.json ← unresolved source disagreements
  .packets/                     ← ephemeral packet-MCP token dirs (blinding transport)
  <model-id>/                   ← one canonical dir per reader model
    <slug>.md                   ← one grounded read per scene reviewed
    checkpoints/ck-ch<NNN>.md   ← native grounded checkpoints, when policy permits
    oracle/                     ← oracle-interview transcripts (optional)
```

- **`<model-id>` = versioned model id**, verbatim as the folder name. Examples:
  `claude-opus-4-8`, `claude-fable-5`, `gemini-2.5-pro`, `gpt-5`, `grok-4`.
  Use the version so a later model upgrade lands in a new sibling dir instead of
  overwriting. Every harness must agree on the exact string.
- `<slug>` = the scene's on-disk slug (the `scenes/<slug>.md` filename without `.md`).
- No model's run ever writes outside its own `<model-id>/` dir.

## Per-scene file format

```
# Cold read (grounded) — <Display Title>

*scene: scenes/<slug>.md · model: <model-id> · memory: <native ck-chNNN | ensemble name ck-chNNN@hash> + raw ch<a>..ch<b> · reader-protocol: v3-grounded-checkpoint*

## Reader reaction

<verbatim reader reaction — felt read, then structured block>
```

One `##` section (no `## Carry-forward state` — there is no chain). `na.py` indexes
`## Reader reaction`, so grounded reads are searchable via the reviews lane.

> **The chained format (retired; archive erased).** The chained lane's reviews
> lived under `<model-id>/chained/` in the old two-section format (`## Reader
> reaction` + `## Carry-forward state`, header `*… · read after: <predecessor>*`).
> The archive was **erased from the tree on 2026-09-26** (author ruling: out-of-date
> reads should not persist in the working tree; git history before that date keeps
> them). The chained sections below remain only as a record of the format; do not
> produce new files in it.

## Story order & scope

- **Story order** comes from `meta/meta-plan-chronology.md` (every `[SCENE]`/`[VIGNETTE]`
  entry in document order; `[EVENT]`s skipped). The orchestrator uses it only for
  ordering/drafted-status — **the reader model never sees it.**
- A run covers a contiguous drafted stretch, in order, stopping at the first
  undrafted gap. The reader for scene *N* is fed the carry-forward from scene *N−1*.

## The carry-forward chain (per model)

- Chains are **per model.** Scene *N*'s input is scene *N−1*'s `## Carry-forward state`,
  read from the **same model's** subdir. **Never mix carry-forward across models** —
  each model is its own continuous reader. (One sanctioned exception: see **Model
  substitution mid-run** below.)
- The book's opening scene has no predecessor → the reader is told it is opening the
  book cold (empty prior state).

### Retention invariant

Every harness MUST preserve established reader memory without preloading an unseen
cast. A character becomes a protected principal only after the jacket, page, or prior
carry-forward establishes them. The next state MUST retain every such principal, the
relationship ledger, and the "what I know that they don't" ledger; it MUST NOT invent a
principal from an implied cast list or harness-side canon. On a retention failure,
retry the same chapter with the specific loss named. After configured retries, write a
durable warning rather than fabricating memory.

### Model substitution mid-run (the sanctioned exception)

A run may lose its model — budget exhausted, model retired, access pulled. Restarting
a long chain from chapter 1 is often not worth its cost, so a run MAY be continued on
a different model by seeding the new model's chain with the old model's carry-forward.
This is the **only** permitted cross-model carry-forward, and it is valid only if all
of the following hold:

1. **The seam is recorded.** The receiving `<model-id>/` dir carries a `README.md`
   naming the donor model, the exact chapter the swap happened at, and why.
2. **Donated chapters keep their donor's metadata line.** Files copied in from the
   donor keep `model: <donor-id>` verbatim. The receiving model must never appear as
   the author of a reaction it did not write.
3. **Only a live chain is donated.** Copy only donor files that are current against
   the present prose and cover; stale files from a superseded run are regenerated by
   the new model, not inherited.
4. **The spliced run is excluded from cross-model comparison on the donated
   chapters.** Those files are byte-identical to the donor's, so counting them as a
   second model's independent read manufactures false agreement. Compare only from
   the seam forward.

A discontinuity in voice or attention at the seam chapter is an **artifact of the
splice**, not a finding about that chapter. Prefer a clean single-model run whenever
the budget allows — a spliced run is a degraded instrument, accepted for cost, not
chosen on merit.

First applied 2026-08-06: `gpt-5.6-terra` continues `claude-fable-5` from chapter 9
(`off-six-fourteen`).

## The cover & jacket copy (what the reader knows going in)

A real reader picks the book up already holding the public volume packet: the cover
board (title **WITH A LONG SPOON**, *Book One*) and the jacket/listing blurb, whose
closing beat is *"Every yes was freely given. That was the problem."* The instrument
shows that exact packet **once, at the volume's opening chapter**. Every later prompt
keeps the cover-board series + volume title in view but does not re-inject the jacket
or tagline. Whatever framing remains must survive as reader memory in the grounded
checkpoint; before the first checkpoint, the raw prior prose is the only memory.
This is deliberate: feeding the marketing copy afresh on every stateless call resets
its dark framing to full strength and dramatically overweights it by chapter 50.

The blurb legitimizes reader knowledge the book *discloses on purpose* (the
configuration — Randi and Pace are secret lovers who chose Vee as their third and
told her nothing; "dread, not mystery"); it does **not** disclose how the book lands.
Every harness MUST use the exact packet in `volume-packets.toml` at the volume entry
and MUST NOT repeat it, whole or thinned, on later chapters.

## Input preparation (what the reader is fed)

The grounded reader gets, inline in its prompt, **only**:
1. the volume's cover-board series + volume title;
2. the display title and **clean current prose**, verbatim — with these stripped
   first, because a real reader would never see them:
   - the leading *italic scene-header note* under the `# Title` (POV/participant/
     purpose gloss);
   - any `[AI]` / `[AI?]` notes or embedded author annotations;
   - any trailing **craft-notes / revision-notes block**;
   - (keep `---` section breaks and everything else verbatim);
3. the exact public volume packet, only when this is the volume's opening chapter;
4. the grounded checkpoint, when a checkpoint boundary exists;
5. the raw clean prose window since that boundary.

Items 2 and 5 are the chapter **as the book ships it**: the clean prose with the
reader-facing date lines (the italic weekday/month/day line at the head of the
chapter and at each dated section, never the year), from
`checkpoint_bundle.reader_chapter_text`. The capture DAG and the structural editor
read the same text. Checkpoint minting and every `prose-sha` stay on the undated
clean prose.

Never pass the reader anything else: a file path, the slug, the chapter's
position/number, the thesis/bible/chronology or anything from `meta/`, the model name,
or any framing of what the scene "does."

## Blindness contract (non-negotiable)

The reader must be unable to reach anything beyond its prompt — no file reads, no
search, no retrieval, no web. In the Claude harness this is enforced by a **hard
tripwire**: after each scene the orchestrator checks the subagent's `tool_uses`, and
any value other than `0` halts the whole run (that scene's review is discarded).
External harnesses MUST provide an equivalent guarantee: the model has no tools/no
retrieval for the reading turn, or the run is invalid. A clean run is tool-free on
every scene.

**The push-in leak (Claude harness caveat).** The tripwire only catches the reader
*reaching out*; it does nothing about design material *pushed in* underneath the agent.
A custom Claude subagent **automatically inherits the project `CLAUDE.md`** (only the
built-in Explore/Plan agents skip it) — so any thesis/craft vocabulary sitting in
`CLAUDE.md` reaches the "blind" reader invisibly. This is why the spoiler-grade
orientation was moved out of `CLAUDE.md` into `meta/meta-orientation.md` (`meta/` is
**not** auto-loaded into subagents), and why `blind-reader.md` carries an explicit
"disregard any project text describing this book — you know only the jacket and the
page" rule. Keep design material out of `CLAUDE.md`, or it re-contaminates the
instrument. (The carry-forward chain is the secondary vector: once a reader writes
leaked vocabulary into its ledger, every later reader inherits it — so a re-run after a
leak fix must start from a **clean seed**, not resume an old chain.)

## Reader reaction — rubric (to this point in the book)

Two parts, in order: a **felt read** (prose) then a **structured block**. Keep them
separate so the tabulation never contaminates the gut response. Quote the page;
body-response before tidy interpretation; don't pad sections with nothing to say.

**Felt read** (a person talking):
- **How I feel about each character right now** — attraction, trust, sympathy,
  discomfort; what moved since last chapter and why.
- **Trust vs. suspicion** — does anyone/anything feel "off" yet? Be precise about
  whether the *text on the page* earned it or there's simply no reason to doubt.
  ("No suspicion of anyone" is a valid, important answer.)
- **Erotic charge** — is it working, where does it peak, where does it go slack/clinical.
- **Friction as a reader** — confusion, boredom, telegraphing, the author's thumb;
  quote the line.
- **The titles — this chapter's, and the book's** — now that the chapter's read, what
  the **chapter title** means and where it points (illuminates / recolors / stays
  oblique / *or telegraphed*); what the **volume/series titles** seem to promise; and,
  only when the supplied packet or checkpoint actually retains it, what the tagline
  adds. Never invent or reintroduce an absent tagline. React as a reader
  following signals, not a critic decoding; "means nothing to me yet" is a valid answer.
- **What I want / expect / dread next** — pull to keep reading; guesses marked as guesses.

**Structured block** (a few tight lines per bold label, grounded in the page):
- **Cast present (in person):** characters who physically appear and act in this
  chapter's scene, vs. mentioned-only names (list those separately).
- **Heat:** an integer 0–3 on its own line (`**Heat:** N — <half-line why>`). Heat is
  **felt erotic charge** — tension and wanting, how hot the chapter ran on the reader —
  **not a count of explicit acts**; a clothed chapter can be a 3. **0** none · **1**
  simmer (charge at the edges; the scene isn't about it) · **2** hot (sustained charge
  doing real work) · **3** peak (the charge dominates; with the hottest chapters in the
  book). Never lowered for lack of nudity/acts; never justified by inventory. Most
  chapters run 1–2; 0 and 3 are the rare ends. A body on display is not heat by
  itself — the score follows the wanting, not the exposure: exposure rendered as
  unerotic earns nothing; unwanted exposure can burn when the page charges it.
  *(Calibration ruling 2026-08-20 — author. Earlier anchors scored tier by explicitness;
  scores minted before this date sit on the old scale — mind the seam when comparing
  Heat curves across dates.)*
- **Romance:** an integer 0–3 on its own line (`**Romance:** N — <half-line why>`).
  **0** none · **1** faint warmth/pull · **2** clear tenderness/intimacy · **3** romantic
  peak (declaration, devotion, a turn in the bond). Scored on the strongest beat,
  independently of Heat.
- **Motifs & images:** recurring images/objects/gestures/phrases noticed — flag any
  that **recur** from earlier chapters (name the earlier appearance) and mark first vs.
  repeat.
- **Symbolism:** anything reading as more than itself — only if the page invited it.
- **Characterization:** is each character landing as consistent and deepening, or
  flattening / contradicting / serving the plot? Name who deepened, who went thin.
- **Pace — within the chapter:** where it dragged or rushed; did it earn its length.
- **Pace — chapter to chapter:** momentum vs. the last chapter and the run — building,
  holding, or sagging; too much of the same beat in a row.

The 0–3 anchors above are shared across all harnesses so ratings are comparable.

## Carry-forward state — contents

The reader's **accumulated** memory (not a review — no craft critique here). It is
**fully retentive — no forgetting, no aging-out** (an earlier design let old memory
"compress with age"; that was disabled because it let hard facts — including a
character's gender — drift by the end of a long book). Two kinds of content:

**Durable ledger — append/conserve-and-amend, don't compress** (carry every prior
entry forward verbatim, amend only what the chapter moved; only strike one when the
book closes it):
- **Who's who** — every named character ever, one-line impression, **gender as
  established on the page**, tagged **in person** vs. **mentioned-only**. Never delete a
  character and never change an established identity — this anchor stops the cast from
  drifting as the book gets long.
- **Relationship ledger — core relationships carried as a standing status** (not a
  delta). For the protagonist's central bonds (in their pairs) and the protagonist with
  herself, three conserved layers each: **(1) State** from a fixed vocabulary
  (strangers · acquaintances · friendly · friends · antagonistic · estranged ·
  attracted · involved [flag: consummated y/n] · fighting · broken up · reconciled; +
  modifiers *secret*, *one-sided*), recorded **surface / true** with page-earned
  transitions only, and milestones (e.g. a first consummation) held as **flags on the
  state, never dropped**; **(2) four bipolar axes** — *warmth↔cold*,
  *isolation↔belonging*, *cherished↔used*, *desire-worked-on-her↔desire-hers* — each
  recording **both poles** where the chapter set them (the character's pole and the
  reader's may diverge; that co-existing chord is the reading); **(3) this-chapter
  delta.** Other pairs stay one-line delta. *(This standing status is the anti-forgetting
  spine — a delta-only ledger silently sheds established facts like the consummation
  over a long chain; the axes are the anti-bias texture — both poles present stops the
  hand-off from propagating dread-only.)*
- **What I know that they don't** — the reader's information advantage, **two-valence**:
  what you know on the *caring* side (someone genuinely loves/protects her) recorded as
  fully as the *using* side; never lose an entry, strike only when the protagonist
  learns it; not, on its own, weightier than what is warm and true on the page.
- **Motif & image ledger** — each recurring image/object/gesture/phrase with a short
  trail of where it has appeared. The spine of motif tracking.
- **Symbolism noticed** — running list of what read as symbolic and its apparent meaning.
- **Open questions** — what's still open; strike each when answered.

**Running memory** (kept, not compressed):
- **Story so far** — plain plot memory; recent chapters detailed, older ones kept as a
  clear, correct spine (who did what to whom, where things stand) — never blurred to
  losing a fact.
- **How I feel — overall** — the mood carried, and where the reader stands with any
  principal *not* held in a core standing status; allow the full range (warmth, trust,
  tenderness, pull, wariness, unease) — don't default to the wary end.

Fold the prior state in and update what changed, but **preserve everything** — the whole
durable ledger and a faithful running memory. The next reader has ONLY this plus the
next chapter — a fact dropped here is a fact the book loses.

## Grounded read (v3) — the chain-free variant

The sections above describe the **chained** instrument: chapter *N* is fed the
carry-forward of chapter *N−1*, a paraphrase-of-a-paraphrase up to ~50 hops deep. Across
that chain hard facts decay — whether Vee and Pace have slept together, who "the
brunette" is — no matter how much retention machinery (standing-state flags, code-level
retention checks, compact/judge passes) is bolted on, because the decay is *the chain
itself*, not a missing instruction. The **grounded** variant removes the chain entirely
and **is now the only live lane** (author ruling 2026-08-19): the chained scripts
(`cold_read.py` chained mode, `blind-reader.md`) are frozen, and every model's chained
reviews are archived under `<model-id>/chained/`.

### The grounded contract

Each chapter is read with **grounded memory** reconstructed from ground truth, not
handed forward by the previous reader:

```
boundary  B = ((N-1)//decade)*decade          # last decade checkpoint strictly < N (decade=10)
memory      = grounded checkpoint ck-ch{B}     # minted under the bounded consolidation policy below
            + raw clean prose of chapters B+1..N-1   # the window since the boundary (real prose, not summary)
this        = chapter N (clean prose)
```

For N ≤ 10 there is no checkpoint (B = 0); the reader gets only the raw window of the
chapters so far (ch 1 opens the book cold). The window is always verbatim prose, and
there is **no reader-reaction paraphrase chain**: no reaction is ever fed into the next
read. Because chapter *N*'s memory no longer depends on reader *N−1*, the reads are
**mutually independent** — they fan out.

### The grounded checkpoint (the memory)

Minted by the **`blind-extractor`** contract
(`.claude/agents/blind-extractor.md`): a spec-blind memory consolidator (not a
reader/critic) that records who's-who (+gender), relationship state, the
dramatic-irony ledger, motifs, symbolism, open questions, and impression. It
reads only the checkpoint and prose it is given.

Volume 1 checkpoints are cold grounded passes over raw clean prose ch 1..B.
After Volume 1, a checkpoint at boundary B is exactly one consolidation hop
from the frozen final native checkpoint of the prior volume: the extractor gets
that seed plus all raw clean prose from the current volume's opening through B.
Every decade checkpoint in one volume uses the **same** frozen prior-volume
seed. For example, `ck-ch060` is native `ck-ch<S>` + raw ch S+1..60; a later
`ck-ch070` is again `ck-ch<S>` + raw ch S+1..70, never `ck-ch060` + raw
(S = the live position of the slug in `ensemble-config.toml` `[checkpoint_seeds]`)
ch 61..70. Thus there is no within-volume checkpoint chain, while the explicitly
bounded one-hop-per-volume consolidation preserves the prior volume's frozen
memory.

The current Volume 3 seam is minted with:

```
tools/checkpoint_extract.py --reader-sequence \
  --seed-checkpoint reviews/cold-read/<model-id>/checkpoints/ck-ch<S>.md \
  --from <S+1> --to 60 \
  --model <native-model> \
  --out reviews/cold-read/<model-id>/checkpoints/ck-ch060.md
```

Volume 4 (the final volume) follows the same rule: every in-volume checkpoint uses
the frozen final Volume 3 native checkpoint plus raw Volume 4 prose from its opening
through the target boundary. It is not rebuilt from the complete raw manuscript, and
it does not use an earlier Volume 4 checkpoint as its seed.

Every newly minted checkpoint records the seed checkpoint identity and hash
(when seeded), the exact raw-range/source-bundle fingerprint, cleaner version,
and extractor-prompt hash. Checkpoints at one ensemble boundary must declare
identical seed and raw-source provenance.

- **`tools/checkpoint_bundle.py`** emits the exact clean source bundle.
- **`tools/checkpoint_extract.py`** performs one native high-effort extraction
  and rejects empty, incomplete, non-stopping, missing-section, or out-of-order
  output. Paid OpenRouter extraction caps output at 80k tokens.
- **`tools/checkpoint_ensemble.py`** builds/checks donor-memory ensembles.
- The frozen feedforward seams are named in `ensemble-config.toml` `[checkpoint_seeds]`.

### Quote-backed checkpoint ensembles

`ensemble-config.toml` defines the `core` ensemble. Its four independent native
sources are Fable, Opus, GPT-5.5, and Sol, all minted at the same boundary with
identical seed and raw-source fingerprints. Terra is a non-voting matcher. It proposes claims
with exact checkpoint excerpts and, for factual claims, exact clean-scene
evidence. Deterministic code admits and renders only claims that pass:

- at least two of four supporting checkpoints and at least two vendors;
- source-verified minimal identity/alias/gender/presence/role as the only
  one-source exception, with a matching allowlisted `entity_subtype` and
  `entity:<subject>:<subtype>` slot;
- cross-vendor quorum for impressions, motifs, symbolism, and other readings,
  phrased as readings rather than facts;
- exact source and scene quotation checks, required section order, unique
  normalized claim ids, and temporal-field validation.

Immutable events/milestones and stable entity facts may carry forward. State,
knowledge, open questions, motifs, symbolism, story interpretation, and
impression are boundary-scoped: each claim records `type`, `valid_from`, and
`superseded_at`. Every later matcher receives and hashes the prior active
ledger. Omission carries a temporal claim forward as unresolved; only a
validated replacement in the same stable slot supersedes it. A nonempty
immutable slot cannot change, and a temporal slot has one active claim unless
multiple motif/symbolism/impression claims explicitly mark themselves as
competing readings. Superseded state remains in audit history but not in the
reader checkpoint. The builder writes the rendered checkpoint, claim ledger,
conflict ledger, owned matcher input/attempt, and manifest. The manifest pins
all source checkpoint hashes, each seed checkpoint identity/hash when
applicable, the clean raw bundle and range, cleaner version, extractor prompt,
matcher contract, and configuration. Any mismatch makes `check` fail
closed and invalidates dependent donor reads.

Matcher proposals are not all-or-nothing: deterministic validation materializes
only exact source substrings (tolerating typography, markdown delimiters, and
whitespace, never semantic fuzz), rejects unsupported candidates individually,
and records every rejection plus per-section coverage in the audit artifacts.
The build still fails closed unless the configured minimum claim count and all
required sections survive; this prevents a technically valid but sparse donor
memory.

Qwen and DeepSeek use `ensemble:core`; native minting is prohibited for both.
Their review headers record the ensemble hash. Their inherited historical
continuity assertions are correlated and count once across the pair, while
their reactions to the raw window/current chapter remain independent. Kimi and
GLM keep native checkpoints. Experimental provenance belongs in metadata, not
parallel model-directory names.

### The grounded reader & harness

- **Reader:** `.claude/agents/blind-reader-grounded.md` — the same blind first-reader as
  `blind-reader.md`, but its memory is the supplied checkpoint + raw window, and it emits
  **only a `## Reader reaction`** (felt read + structured block). It writes **no
  carry-forward** — there is no chain to feed — which removes the entire
  retention/compaction apparatus from this path.
- **Harness:** `tools/cold_read_grounded.py` — assembles the prompt per chapter
  (cover-board line + optional volume-entry packet + checkpoint + window + chapter),
  runs the reader at **low effort** (high turns a reader into a critic), caps paid
  provider/API reactions at **18k output tokens**, and writes
  `reviews/cold-read/<model-id>/<slug>.md`. It refuses rather than mint a missing
  checkpoint implicitly (`--check` lists what a range needs; minting is a separate,
  higher-effort job). `--emit-prompt N` prints a chapter's
  fully-assembled prompt to stdout, so a Claude `blind-reader-grounded` subagent (which
  consumes no API tokens) can be driven by hand for the same chapter.

### Grounded file format

```
# Cold read (grounded) — <Display Title>

*scene: scenes/<slug>.md · model: <model-id> · memory: <native ck-chNNN | ensemble name ck-chNNN@hash> + raw ch<a>..ch<b> · reader-protocol: v3-grounded-checkpoint*

## Reader reaction

<verbatim reader reaction — felt read, then structured block>
```

One `##` section only (no `## Carry-forward state`). `na.py` indexes `## Reader reaction`,
so grounded reviews remain searchable via the reviews lane.

### The packet is injected once

The grounded harness supplies the exact volume packet only at that volume's opening
chapter. Later calls retain the cover-board series + volume title but do not receive
the jacket or tagline again — including chapters 2–10, where B = 0 and the raw prose
window is the reader's only memory. A later checkpoint may retain whatever framing
survived consolidation; exact jacket/tagline retention is not required. This bounded
policy is intentional: refeeding the marketing copy on every stateless chapter would
restore its dark framing to full weight each time and dramatically overweight it by
chapter 50.

### Minor position leak (accepted)

The grounded checkpoint states it covers "through chapter B" and cites chapter numbers in
its ledger, so a grounded reader knows roughly how deep it is — a mild position signal the
chained reader lacks. The window and this-chapter delimiters are **title-only** (no
numbers) to keep the leak to the checkpoint's own memory, where it is inherent and
harmless.

### Parallelism the design enables (two waves)

Within Volume 1, checkpoints are independent raw-prose passes. In later
volumes, each boundary depends only on the same frozen prior-volume seed and
that boundary's current-volume raw prose, never on another checkpoint in the
same volume. Once the seed is available, checkpoint boundaries can therefore
fan out in parallel; reader reactions are independently parallel as well. A
full Volume 1 run is two fan-out waves, not a 22-deep serial chain: **(1)** mint
ck-010/020 in parallel; **(2)** fan out all 22 reads in parallel.
`cold_read_grounded.py` implements both: `--jobs N` runs wave 2 as N concurrent
reads (bounded pool of reused codex sessions — measured 3.1× at N=4 on terra),
and `--auto-mint` runs wave 1 as parallel checkpoint mints first. The whole
Volume 1 DAG in one command:
`tools/cold_read_grounded.py --model <id> --to 22 --auto-mint --jobs 8`. Order
never affects a read's result, so concurrency is free correctness-wise.

### Panel QA & recovery

**`tools/checkpoint_qa.py`** runs a fixed ~20-check battery over the panel's decade
checkpoints (default) or per-chapter reads (`--target reads`), scoring every model at
each story point. The checks encode facts the panel agrees on — identity discipline
(e.g. `randi-not-redhead`, the ch48 failure mode), consummation flags, the secret pair,
dramatic irony, gender, blindness/leak, checkpoint structure — each gated by an
`activates_at` chapter. For checkpoint QA, native reader memories are independent
units. Every shared `ensemble:<name>` donor memory is evaluated once, regardless
of how many active readers consume it; donor reactions remain separate under
`--target reads`.

Two signals, deliberately separated:
- a **minority** model failing a **critical** check its peers pass (≥`TRIGGER_MIN_PEERS`
  peers) → a **re-run candidate** (that one artifact);
- a check the **whole panel** fails → a **mis-calibrated check**, not a model error
  (reported as LOW-CONSENSUS; fix the check). Calibrating against the live panel this
  way caught three check bugs before they triggered spurious re-runs.

Triaged-and-kept failures go in the `ACCEPTED` list (and `reviews/cold-read/QA-NOTES.md`)
so they report as ACCEPTED, not fresh candidates — the reads-equivalent of the style
linter's `--ack`. Re-run against the whole panel next time the prose or a checkpoint
changes.

**Recovery — nothing cascades.** Because reads are independent and checkpoints are each
grounded from raw prose (not chained), every failure is confined, and a model is never
"lost" the way a broken chain lost it:

- **A bad read (reaction)** contaminates no later chapter. It is the instrument's
  *measurement*, so it is **never hand-edited**; re-run once (blind), and if it
  reproduces, **annotate** it (QA-NOTES + `ACCEPTED`) and keep it. Impact: one chapter.
- **A bad checkpoint (memory)** affects only its own decade's reads (later decades are
  independent re-derivations). Repair it **in place** by correcting the wrong fact toward
  what is on the page in that span — **never** adding future/planning knowledge — with a
  provenance line in QA-NOTES; or re-mint it if broadly wrong. Then re-run the reads in
  that decade. Editing memory is legitimate (it is a factual substrate); editing a
  reaction is not.
- **Model substitution** needs no "splice seam" (unlike the chained instrument): a
  failing/retired model can be swapped per-chapter, since each read stands alone. Keep
  one model per column only for clean cross-model comparison.

## Synthesis

One `SYNTHESIS.md` per model (in its subdir), for multi-scene runs: the arc-level
trajectory — trust/attraction/sympathy/suspicion per character; where suspicion of
Randi first leaks and whether the text earned it; where sympathy for Pace peaks and
wobbles; erotic momentum; telegraphing / thumb-on-the-scale clusters. Cross-model
comparison is done by hand across the per-model syntheses.

## The panel's memory is the slot consensus (author ruling 2026-11-02)

`[panel].checkpoint_source = "consensus"` (ensemble-config.toml): every panel reader reads
`reviews/cold-read/fact-consensus/ck-ch<B>.reader.md`, written deterministically by
`tools/fact_consensus.py` from (1) the audited consensus facts and (2) the agreed readings.
A reader block may still override it; ids off the panel stay native. The `core` ensemble is
retired (kept for history).

- **Facts:** four slots (anthropic, openai, google, diversity) each extract quote-backed
  claims from raw ch1..B, every time (no lineage); a claim enters when ≥ 2 slots agree; the
  evidence audit then removes readings that slipped into the fact sections. Contract and
  history: capture-panel SPEC "Consensus fact memory".
- **Readings** (Impression, Symbolism, Open questions): the same slots, quote-backed,
  admitted at ≥ 2 slots. Complementary readings all stay; a pair the matcher marks as
  opposed is labelled `⟷ competes with`, never dropped.
- **Why:** sol, argon and glm had no native checkpoints (the panel could not read past
  ch10); opus's native ck-ch050 copied a line of Volume Three's jacket into memory, which
  the jacket guardrail blocks for ch51–60; `core` pinned exact model ids and per-model
  lineage and had no artifacts since 2026-10-11.
- **Pilot (2026-11-02):** sol and argon cold-read ch36, ch45 and ch56 under consensus and
  under opus's single-model checkpoints (`reviews/cold-read/pilot-*`): continuity at parity,
  no contamination seen either way; consensus adopted for its operational gains.
- Capture readers use the same facts but never the readings (capture-panel SPEC "Memory v3").

## Revision reads and the Anthropic lanes (author ruling 2026-11-03)

- **Routine Anthropic cold reader: `claude-sonnet-5-5`.** `claude-opus-5-5` is on demand
  (`[panel].available`). On ch1–10, same prose and memory, sonnet matched opus on what
  landed and on the obvious structural complaints (the siren, the Smoothie Bird rerun) but
  shared only ~40% of opus's friction points and caught 2 of the 4 then-live critiques opus
  caught (it missed the ch1 POV slip and the ch7 text-back gap). Sonnet costs about half
  per read (list $2/$10 vs $4/$20 per M tokens; ~4k vs ~6k output per read).
- **After a substantive revision, also run opus on the rewritten chapter(s):**
  `--models claude-opus-5-5`. Its line-level criticism (continuity, POV, over-explanation)
  is what revisions most need.
- **Reach of an edit.** Chapter N reads ck-ch<B> + raw B+1..N−1 + N. A local edit to
  chapter k leaves at most 10 reads truly stale: k itself and the chapters after it to the
  next boundary (window). Later reads change only through the rebuilt checkpoint facts. A
  STRUCTURAL revision (merging, inserting, removing chapters, moving a reveal) can change
  those facts and renumber every later chapter, moving the decade boundaries — every later
  read is then stale. Batch structural changes and do one pass per volume: opus on the
  rewritten chapters, sonnet elsewhere; rebuild the consensus checkpoints from the change on.
- **A stale checkpoint stops the run.** `cold_read_grounded.py` and the stage oracle refuse a
  checkpoint whose recorded bundle no longer matches chapters 1..B (consensus; native: any of
  those chapters edited since the mint). Rebuild it first; `--allow-stale-checkpoint` is
  author-approved only and marks the review's `memory:` header `(STALE, allowed)`.
- **Reading Anthropic friction.** Anthropic lanes criticize every chapter at about equal
  volume. Judge a complaint by concentration and corroboration, not presence:
  `tools/friction_check.py` ranks passages REAL / TASTE / CONTESTED / NOISE.
