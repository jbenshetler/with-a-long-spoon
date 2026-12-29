---
name: wals-reader-signal
description: Interpret capture-panel scores, gate notes, volume-end notes and cold-read complaints before proposing any change on their strength. Sorts drag into three kinds (line, chapter, structural loop), says which instrument can see each one and what evidence each needs, corrects for each model's complaint base rate, and protects quiet chapters that carry design weight. Use whenever the author asks whether a chapter or stretch drags, what readers say about a chapter, whether a fix is justified by reader feedback, or before proposing cuts, folds, merges or relocations on reader evidence. Flags and proposes; the author rules.
---

# wals-reader-signal — reading the readers before acting on them

Agreed with the author 2026-12-28 after a session in which structural fixes (fold
{{Two Towels}} into {{A Round}}, relocate {{Swim Lanes}}, rebuild {{Gone}}) were proposed
from end-of-volume summaries without reading the chapters, their gates or their
triage docs, and were withdrawn one by one. The rules below are what survived.

The standing instrument rules live in `reviews/capture-panel/SPEC.md`; this skill
applies them and does not restate them:
- **Reading a capture dip** (`:268`, 2026-09-10): CAPTURE measures pull, not quality;
  a breather is designed to run lower; a dip is a finding only with no rebound, a trust
  drop, a real exit moment, or a place in ch1–4.
- **A complaint against a high score** (`:302`): classify (appetite / craft / trust /
  self-disqualifying) before weighing; convergence across *models* outranks personas;
  correct for lane.
- **ALMOST-STOPPED base rates** (`:704`) and **at a 9 or 10** (`:1279`): the absolute
  rate is model temperament; a flag at 9 is often the line that hit hardest.
- **Read-to-read variance** (`:1285`): one re-read moves a lane about ±1; state movement
  per lane.
- **vol-ask v2** (beside the volume-file rules, 2026-12-28): the volume note's SAG and
  BUILT lines.

## The three kinds of drag

| Kind | What it is | Seen by | Evidence bar | Fix |
|---|---|---|---|---|
| **Line** | A stretch inside a chapter: a catalogue, a choreography, a reflection lap | Gate ALMOST-STOPPED / WHY quoting the passage; volume notes naming a type ("shoe-store lists") | The quoted passage, weighed against `praise_check.py` and the triage doc's Protected positives | Line edit; `wals-description-check`; `wals-close-third` |
| **Chapter** | A chapter with no reason to exist: no question, nothing changes, a recap of what the reader already has | The gate WHY saying so about the *chapter*, plus the dip rule | WHY names the chapter's purpose, not a passage, on two or more vendors from low-base-rate lanes; the dip rule's conditions | Re-purpose, compress or merge that chapter |
| **Structural (loop)** | A shape repeated across chapters, each instance fine on its own | The volume-end note naming a *pattern*; the structural-edit consensus (`audits/structural/vol<N>/consensus.md`) | Two or more vendors naming the same pattern at volume level, or one plus structural consensus. Chapter scores are **not** expected to show it | Vary or elide one instance in place first; fold, move or cut chapters only if that fails |

### What each instrument can and cannot see

- **A chapter gate** gets the fact checkpoint, the raw recent chapters and the reader's
  own earlier reactions, and is asked about this chapter. It judges the chapter on its
  merits, so a loop instance can score 9. It **does** catch short-range repeats inside
  its raw window ("the whole truck story played back a second time"; "the whole
  afternoon told a second time within two pages"), which is what drove the
  {{Leave No Trace}} Cassie trim. It cannot see a template repeating ten chapters apart.
- **A volume-end note** (`gate-chNNN.vol.md`) looks back over the whole volume, so it is
  the only capture instrument that compares chapters with each other. It is sharp on
  loops and loose on location: it names chapters from memory and mixes chapter, passage
  and pattern complaints in one paragraph. Sort every claim before acting on it.
- **Scores saturate.** From ch13 on, Volume 1 runs 8–10 on nearly every default lane.
  A high score does not clear a chapter of a loop; a loop claim does not override a high
  score without volume-level convergence.

## Rules

1. **A volume note that names one chapter is a chapter complaint.** That chapter's gates
   and triage doc decide it. Worked case: Helium's volume note on {{Two Towels}} ("Pace
   stacking powerlifter-woodworker-chef-patent-inventor-couturier onto one resume") was
   treated as a loop and became a proposal to fold the chapter. The chapter scores 8–10 /
   9–10 on every default lane with no exit moment; Helium's own note calls it a passing
   eyebrow; and `meta-triage-two-towels.md` had already accepted the stack (2026-08-15,
   "the list *is* the structure"). Withdrawn. What remained was line drag (the
   shoes/kitchen/office stretch, three Sonnet and DeepSeek notes).
2. **A quiet chapter with a design role is never chapter drag on scores alone.** Read its
   arch, note and triage docs first: a wound, a plant, a breather before a turn. Worked
   case: {{Water Wings}} dips to 7/8 on Sonnet and DeepSeek against {{Tannin}}'s 9s, which
   meets a naive two-vendor bar, but both notes name a passage (the locker description;
   "He wasn't gorgeous" with the thumb put back by the next line), and the chapter defines
   Vee's wound.
3. **Discount by the lane's complaint base rate.** Measured on Volume 1 chapter gates
   (ch1–26, 2026-12-28), share of gates carrying any drag or stop note: Sonnet 5.5 ~51%
   (20 outright, 33 written as "none. X ran long"), Ergo ~29%, Helium ~10%. MiniMax (~87%)
   and DeepSeek (~93%) mostly quote peaks in the field ("Don't answer tonight."; "not a
   stop"), so their raw rate is not a drag rate; read the reason. Anthropic lanes have
   good recall and poor precision: a Sonnet note is a lead, a Helium note is evidence.
   Re-measure when the roster or the prompt changes.
4. **The volume prompt solicits.** A sag named by one reader may be prompt pressure. Under
   vol-ask v2, count `SAG:` lines by kind across vendors; weigh `then` above `hindsight`
   for chapter and passage claims; a `hindsight` pattern is plausible loop evidence.
   Notes without the `vol-ask-v2` header tag were written under the old prompt, which
   presumed a sag.
5. **Count praise beside every complaint.** `tools/praise_check.py --slug <slug> --text
   "<prose>"` before proposing any cut; `BUILT:` lines name repetition readers felt
   *building*, and a designed rhyme with BUILT support stands.
6. **Retired lanes are evidence but cannot be re-checked.** Weight a retired model's lone
   note (e.g. gpt-5.6-sol's "courtship pattern") as one reader.
7. **A before/after compares like with like.** When a revision is judged by re-reading,
   the baseline is the old prose read under the *same* prompt (a split experiment,
   `capture_dag.py --experiment`), never the old gate if the prompt has changed since.
   Worked case: {{Fed}} (ch18), 2026-12-29, first compared against old-prompt gates;
   the same-prompt bistro reads (`split-experiments/gate-fields-v1/`) are the baseline.
8. **A Sonnet DRAG alone is never actionable.** The gate's DRAG field gives Sonnet 5.5 a
   slot it always fills: on {{Fed}} both Sonnet lanes named a drag on both the bistro and
   the salon read (4 of 4), each time a different passage, and flagged the Leo exchange
   only on the second read though it was word for word the same; no other vendor named
   any drag on either. Act on a DRAG only when a second vendor names the same passage.
   Sonnet's AGAIN and PEAK held up against the other vendors; read those.
9. **Smallest fix first.** Line before chapter before structure; within structure, change
   an instance in place (elide the recount, keep the reception) before moving or merging
   chapters.

## Procedure

1. **Gather, don't summarize.** For each chapter in question: the default-lane gate
   scores (`tools/cold_read_config.py` prints the roster), each gate's ALMOST-STOPPED and
   WHY verbatim, the volume-end notes' SAG/BUILT lines (or their sag sentences under the
   old prompt), and the structural consensus. A shell loop over
   `reviews/capture-panel/<model>/dag/<persona>/gate-chNNN.md` is enough.
2. **Read the settled record.** `meta/meta-triage-<slug>.md` (Left standing, Protected
   positives), the chapter's note and condensed docs, `audits/structural/rulings.md`, and
   any author ruling in the arch docs. A complaint already ruled on is not re-raised
   without new evidence.
3. **Read the prose.** The chapter itself, and every chapter the fix would touch. No
   structural proposal from summaries.
4. **Classify each complaint** by kind (line / chapter / structural) and by the SPEC's
   classes (appetite / craft / trust / self-disqualifying), apply the base-rate discount,
   and check convergence.
5. **Report to the author**, per finding: kind, the lanes and their verbatim lines with
   `file:line`, base-rate weight, the praise tally, the settled rulings that touch it, and
   the smallest fix. State plainly when the evidence does not support a change.
6. **Flags and proposals only.** Nothing is edited until the author rules; a ruling goes
   into the chapter's triage doc or the plan doc it concerns.
