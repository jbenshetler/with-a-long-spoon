---
name: wals-structural-edit
description: Run the blind structural edit of a volume end to end — re-mint stale fact memory, re-read the volume with the capture panel and the cold-read panel, get developmental-editor letters from the structural panel, build the 2-of-N consensus, refresh the metrics, reconcile against the plan and rulings — then triage every finding as useful feedback or focus-group pressure before anything reaches the author. Use when the author asks to re-run the structural editors, check whether structural fixes landed, or price a structural pass. Flags and proposes; never edits prose; paid lanes only with the author's authorization for that run.
---

# wals-structural-edit — whole-volume diagnosis, adjudicated

Blind developmental editors read a volume from the raw prose and the jacket, and
nothing else (`tools/structural_edit.py`, prompt `audits/structural/prompts/diagnose.md`).
Their findings count only when two or more raise them. The capture and cold-read panels
are the reader evidence the findings are judged against. The reconcile sets each
finding against the plan and `audits/structural/rulings.md`. **This skill's last step —
the triage — is the point: an editor finding is a question, not an instruction.**

## Step 0 — price it, then wait

Price before spending. **OpenRouter is paid and needs the author's explicit authorization
for this run;** roster membership is not authorization.

1. Rosters: `tools/cold_read_config.py` (never restate model lists). The structural panel
   is the set named in the last structural commit (`git log -i --grep=structural`); the
   author may change it.
2. Bundle size, free: `tools/structural_edit.py diagnose --volume N --dry-run`.
3. Logged costs from the last run: every paid call prints `  cost <label> <model> in= out=
   usd=` to stderr. Sum the previous run's logs (`rg --no-filename -o 'usd=[0-9.]+'`).
   Scale by bundle size and chapter count.
4. Staleness, free: `tools/capture_dag.py --to <last> --check-stale` (prose and STALE
   FACTS) and `tools/cold_read_grounded.py --check --model-id <id> --scope volN`.
5. Report a table per step — fact mints, capture, cold reads, letters, free steps — with
   the total and the variance (reasoning-heavy models swing most). **Price every step you
   will run, including the cold reads.**

## Unfinished volume — planned-chapter synopses (author 2026-12-17)

A volume can be run before every chapter is drafted, to catch a structural problem
while it is still cheap. By default the bundle holds only the drafted chapters and tells
the editors not to count the gap. When the gap matters (it sits before a climax, or a
planned chapter's place or worth is undecided), give the editors a **synopsis** of each
missing chapter:

1. **Check where the gap falls**: `volume_scenes.volume_slugs(N, drafted_only=False)`
   against `drafted_only=True`. Say which chapters are missing and what the letters
   can't judge without them.
2. **Draft the synopses** in `audits/structural/synopses/vol<N>.md`: one `## <slug>`
   section per undrafted chapter, first line `Title: <display title>`, then a short
   synopsis of **what happens on the page**: the date as a reader would see it, who is
   present, what they do and say. Never intent, design, reread charge, thread names,
   or anything from a planning note's *why*. Source the events from the chronology entry
   and condensed brief, then strip them. The tool refuses planning vocabulary
   (`SYNOPSIS_BANNED` in `tools/structural_edit.py`: `{{`, backticks, reread, seed,
   payoff, plant, thread, undertow, …), but the screen is the author's.
3. **The author approves the file before any letter runs.** It goes to blind editors.
   Show each synopsis in a text fence; record the approval date in an HTML comment at
   the top of the file.
4. **Run as usual.** `diagnose` and `consensus` pick the file up automatically; each
   synopsis is slotted in place as `PLANNED CHAPTER, not yet written (after chapter n)`,
   and the editors are told to judge it for placement and function only, never prose,
   and to leave it out of the CHAPTER MAP. Quotes verify against the prose only, so a
   quote from a synopsis is marked unverified. `--no-synopses` leaves them out; use the
   same choice for `diagnose` and `consensus` (synopses change the bundle hash).
5. **Triage**: a synopsis reads thinner than prose. A finding that a planned chapter is
   slight, rushed or summary-like is an artifact of the synopsis, not a finding. What
   the letters can test is order, placement, whether the chapter does a job no drafted
   chapter does, and whether the approach to what follows holds.
6. When a chapter is drafted, delete its synopsis (the tool refuses a synopsis for a
   drafted chapter).

## Step 1 — fact memory (only if stale facts are reported)

Edits that add a plot event later chapters refer to make the consensus fact checkpoints
stale. For each stale boundary B:

    tools/fact_consensus.py --to B --reextract
    tools/fact_consensus.py --to B --readings --reextract
    tools/fact_consensus.py --to B --reader

Run boundaries in parallel. Check each audit line (`CONTRADICTED`, `UNSUPPORTED`) and
bring the author any nonzero count. Capture and cold reads must wait for this step.

## Step 2 — capture re-read of the volume (paid lanes)

**`--fresh` re-reads only the `--to` chapter.** A whole-volume re-read needs the
volume's gates removed from each default lane first (they are in git), then a plain run
from chapter 1, so every gate reads against reactions to the current text:

    for m in <default lane models>; do rm reviews/capture-panel/$m/dag/romance-graduate/gate-ch0{01..NN}.md; done
    tools/reader_batch.py capture --to NN --paid-ok

Then `tools/capture_delta.py --chapter <n>` for every changed chapter: verdict, p-value,
probability improved, effect per lane. Collect every non-empty ALMOST-STOPPED/WHY.

## Step 3 — cold reads of the volume (paid lanes)

    tools/reader_batch.py cold --scope volN --fresh --paid-ok

Retry a failed read with `tools/reader_batch.py cold --models <m> --from n --to n --fresh
--paid-ok` (calling `cold_read_grounded.py` directly routes OpenRouter ids wrong). Skim
for refusals and short reads.

## Step 4 — letters, consensus, metrics, reconcile

    tools/structural_edit.py diagnose --volume N --fresh --models <panel> --paid
    tools/structural_edit.py consensus --volume N
    tools/structure_metrics.py --volumes 1 2 3
    tools/structural_edit.py reconcile --volume N --model gpt-5.6-sol

Letters may run alongside Steps 1–3; the reconcile waits for all of them.
**A paid editor can spend its whole output cap on reasoning** (finish=length, missing
LETTER; gemini-4-carbon did on 2026-11-29 and left the panel for gemini-4-neon) — retry it
once at `--effort medium`; if it fails again, run consensus without it and say so. A letter from an older bundle is skipped by consensus; name it.

## Step 5 — triage (the standing standard in `rulings.md`)

For every finding, before it reaches the author:

1. **Label it** — reading-failure, fix-not-landing, editor-prior, different-book (the
   standard's definitions), using the reconcile's FEEDBACK and READERS lines and your own
   check of them.
2. **Compare with the last run.** `git show <prev>:audits/structural/volN/consensus.md`.
   For each ruling marked "acted on", say whether its finding is gone, registered (the
   editors quote the fix), partly landed, or persists — a table.
3. **Severity is not weight.** It is a ranking inside each letter; when fixes remove
   problems the survivors are promoted. Compare counts across runs, never one finding's
   label.
4. **Bring the author:** reading-failures and fix-not-landing items as decisions, with
   the reader evidence; editor-prior and different-book items in one short list, each with
   its ruling, so they are seen and not relitigated.

## Step 6 — record and commit (only when asked)

Rulings go in `audits/structural/rulings.md` under the volume, dated, in the author's
words; a ruling that changes a craft rule also goes in the owning `meta/` doc. Commit the
run as one batch: letters, consensus, metrics, reconcile, gates, cold reads, fact memory,
with the paid spend in the message.
