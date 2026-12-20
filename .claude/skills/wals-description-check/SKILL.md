---
name: wals-description-check
description: Evaluate descriptive passages in a drafted chapter (settings, set pieces, inventories of clothes/objects/rooms, a character's appearance, landscape, food) for whether the detail grounds the scene or sags it. Uses the author's rule from the Dancer and Water Wings rulings (2026-12-19): specific detail is almost never the problem; detail sags when it arrives before the scene has a question, no one in the scene is acting on it, it is stacked item by item, or it restates an appraisal an earlier chapter already made. Weighs reader complaints against praise and design notes before proposing anything. Flags and proposes; the author rules. Use when the author asks whether a description is too long, whether a setting sags, how to balance grounding detail with pace, or to act on capture/cold-read complaints about inventories, montages, or "a lap too long".
---

# wals-description-check — grounding detail vs. sag

The author's position (2026-12-19): **specificity is the point** — "I can see what the
author sees" — and the quick, replaceable setting is what they dislike in romance. The
consistent craft advice (ground scenes in physical detail across the senses) is right.
So this pass never asks "is there too much detail?" It asks **what each detail is doing
at the moment it arrives.**

Flag and propose; the author rules on every item. Never rewrite prose off this pass
without approval.

## The tests

Worked case for 1–5: Dancer's mall (`dancer.md:69–245`). Two deepseek readers hovered
for seconds at `:69` ("a lap of it… for no reason but the lap") and `:73` (the kingdom
at center court, listed item by item); every model praised the Santa sequence that
follows, which is denser in specifics. The difference is not quantity.

1. **Inert or event?** Detail a character touches, reacts to, uses, or discovers reads
   as story (`:85`, Vee "read it and then read it again"; `:207`, Santa up close is
   young). Detail the narrator lays out before anyone acts is a camera pan (`:73`).
   *Grounding is what the POV character does something with.*
2. **Before or after the scene's question?** Readers tolerate a set once they know why
   they are in it. `:73` precedes the pet-photo premise (`:85`) and Randi's
   problem-solving face (`:93`); placed after, the same paragraph is a caper's stage.
   A fix is often **reordering** (let her eye meet the sign first), not cutting.
3. **One unreplaceable detail, or a complete list?** The author's dislike of
   replaceable settings is answered by the single detail no other book has ("drifts you
   could see the seams in" — no reader complained), not by completeness. The complaint
   is *stacking*: "listed one at a time." Keep the detail that is this book's; let the
   generic items go, so the reader's eye builds the rest.
4. **Senses compressed into motion, not added as items.** "The shop was hot and
   jingling and smelled of plastic pine" (`:97`) — three senses in one clause, while
   Randi is already moving; unflagged. Multisensory grounding sags only when each sense
   gets its own sentence while nothing moves.
5. **Rhythm against what came before.** Patience is shortest right after a peak.
   Dancer follows "the heaviest night in the book"; an idle beat there costs more than
   the same beat mid-chapter. Idle beats after a peak should be the shortest — but a
   designed languor (playing hooky from grief) may still earn one.
6. **Restatement across chapters.** A description can be fine in itself and still sag
   because the book already made that appraisal. Water Wings `:45` ("He wasn't
   gorgeous… A regular face… any boy from the dorms") re-ran Substitution `:65` (the
   ordinary face) and `:105` (not like the boys she knew); two personas flagged "a
   second pass over the same inventory." **Keep what is new** — her verdict, where she
   is when she thinks it (the towel, the curl), the behaviours that attract her — and
   let the restated appearance go. The idea (he is not a generic hot guy) is
   load-bearing; its repetition is not.

**Do not flag:** detail that is doing designed work even when it reads as inventory —
class rendered in objects (`meta-arch-vivienne.md`, *Material world*: the closet, the
clearance wall, the shoe hunt), food as the book's structure, the scene shapes the
`line-editor` persona already exempts. Those get "one lap fewer," never removal, and
only with praise and design checks clean.

## Procedure

1. **Load.** The meta read list from `CLAUDE.md`, then the authoring projection
   (`tools/checkpoint_context.py --scene <slug> --check`, then without). Read the whole
   chapter. Read `meta/meta-triage-<slug>.md` (*Left standing*, *Protected positives*).
2. **Find the passages.** Every paragraph that is mainly description: setting entries,
   set pieces, inventories, appearance, landscape, meals, montages.
3. **Reader evidence.** For each, `rg` the chapter's capture gates
   (`reviews/capture-panel/*/dag/*/gate-chNNN.md`) and cold reads for ALMOST-STOPPED
   lines and hover language ("thumb hovered", "checked the percentage", "a lap too
   long", "montage", "inventory", "listed"). In this corpus "thumb hover" defaults to
   impatience followed by recovery — read what follows it. Record **convergence**
   (personas × models) and the chapter's scores. A single-reader hover that recovers
   inside a chapter scoring 9+ in every run is not a finding. Use deepseek for scale;
   sol barely discriminates. One deepseek volume pass drifts ±0.4 on its own (SPEC
   "Noise floor").
4. **Praise.** `tools/praise_check.py --slug <slug> --text "<candidate words>"`, and
   `rg` the gates for the idea in other words. Put the tally beside the complaint.
5. **Design notes — before proposing any cut.** `rg -n -F` a distinctive phrase of the
   candidate words across `meta/` (condensed, note, triage, arch, plan docs). A
   descriptive clause may carry a designed rung, plant or echo that no reader names.
   (Water Wings 2026-12-19: the cut "and young… any boy from the dorms" was a recorded
   half-rung of the age reveal, `meta-condensed-substitution.md:20`, found only after
   the cut was applied.) Also check later chapters that recall the passage
   (`tools/orphan_refs.py`).
6. **Classify** each passage against tests 1–6: *grounding* (leave), *sag* (name the
   test it fails), or *designed* (leave, with the doc that says so).
7. **Present one at a time** (the `wals-close-third` display): the paragraph as it
   stands in a ```text fence with the candidate words in bold, the result, the reader
   evidence (convergence, scores, exact quotes), the praise tally, any design note, and
   lettered options — usually (a) cut the generic items and keep the unreplaceable one,
   (b) reorder so the scene's question comes first, (c) leave it. Recommend one.
8. **After an approved edit:** `na.py style <path> --severity error`, then plain (paste
   ASK hits, never act on them); `praise_check.py --slug <slug>` bare over the diff;
   `orphan_refs.py --slugs <slug> <recallers>`. Record the ruling in
   `meta/meta-triage-<slug>.md` — what went, what was **left standing as designed**, and
   why — and update any meta note the edit touches.

Commit only when the author asks. Capture re-reads to verify an edit are
chapter-local and need the author's authorization for paid lanes.
