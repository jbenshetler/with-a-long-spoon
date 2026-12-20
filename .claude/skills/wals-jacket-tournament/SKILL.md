---
name: wals-jacket-tournament
description: Write or rewrite a volume's jacket copy (cover blurb) by tournament — diverse drafter models write candidates from the volume's prose, a mechanical gate removes quoting and age-coded words, a cross-vendor judge panel ranks the drafts blind, the best go back to their own drafters for revision, repeat, and the author picks from the finalists. Keeps a ledger of how often each model's drafts are promoted, so model fit can be judged over runs. Use when the author asks for new jacket copy, a blurb rewrite, a jacket for a volume whose plan changed, or to compare models as copywriters. Paid lanes only with the author's authorization for that run.
---

# wals-jacket-tournament — jacket copy by tournament

Harness: `tools/jacket_tournament.py` (design: author 2026-12-18). Copy rules live in
`meta/meta-blurb.md` (its header and "No 'girl'…" rule); the volume's plan, strands and
**jacket-promise table** live in `meta/meta-plan-volume-arcs.md`. A jacket may promise
only what its volume delivers.

## Step 0 — preconditions and price

1. The volume's section in `meta-plan-volume-arcs.md` is current (plot, strands,
   promise table). For an unfinished volume, its planned chapters have approved
   synopses (`audits/structural/synopses/vol<N>.md`, see `wals-structural-edit`).
2. Dry run, free: `tools/jacket_tournament.py --volume N --dry-run` — prose size, lanes,
   which are paid.
3. Price it. Drafters read the whole volume once (round 1) and revise from the brief
   after; judges read only the brief and the candidates. Use the `cost … usd=` lines of
   the last run (`audits/jacket/vol*/<run>/`) and scale by prose size. **OpenRouter is
   paid and needs the author's explicit authorization for this run.**

## Step 1 — run

    tools/jacket_tournament.py --volume N --paid

Defaults (author 2026-12-18): drafters **opus, sol, kimi, glm, deepseek**; judges
**astra, neon, ergo** (three vendors, an odd panel; fable dropped as too close to opus);
2 angles per drafter, 3 rounds, top 3 promoted. Narrow with `--drafters`/`--judges`;
never add a paid model the author did not name.

**Ergo as a judge (author 2026-12-18):** it reasons past its budget. It runs at medium
effort under the `jacket-judge` policy (40k output cap); a judge with no usable ranking
is left out of that round, never filled in. If ergo fails again, drop it from the
panel. **Substitute: muse-wonder** — a strong drafter but costly on full-volume input
(~$4.9/M tokens in on the 2026-12-17 structural letters: ~$0.55 per Vol 2 read), and
cheap as a judge (brief plus candidates, ~15k in, little reasoning: ~$0.08 a call).

**The gate** (before any judge): no 6-word run shared with the prose, no italicized
quotation (book titles exempt), no age-coded word from the jacket rule, 120–320 words.
A failing draft gets one repair. 5-word shared runs and the wider retail-screen words
(young, little…) only warn: a common phrase collides by chance, and the accepted
jackets use "a young mathematician." **Quoting is the known failure** (author
2026-12-18): a line the reader meets later should meet them fresh.

**The brief** every drafter and judge gets: the volume's summary; from `meta-blurb.md`
its header, **Blurb design goals**, **Genre & positioning** and **Craft discipline**; the
reader personas, labelled by role — **targets** rom-grad-bicurious (era 2, the reader the series was written for; author 2026-12-19) and fsog-refugee,
**warn off** dark-romance (era 2, 2026-12-19), **secondary target** sapphic-reader (era 2; was queer-woman; role changed from don't-over-promise 2026-12-20, guards in `meta-blurb.md` design goals), and warn the
f/f-averse (`reviews/capture-panel/personas/`; author 2026-12-18); the volume's arc
section; and the previous volume's jacket. Judges score reader fit first.

**The line bank:** each judge may nominate two sentences from drafts outside its top
three; lines two judges nominate (else the best single nominations, up to three) are
offered to the revising drafters, who may adopt at most one. The ledger credits the
source model ("lines banked/adopted"): a model whose drafts lose but whose lines get
borrowed writes good sentences and weak structure.

**Length (author 2026-12-18):** 150–200 words, hard gate 130–230, the series line
excluded; the first two sentences sit above the store's fold.

Judging is blind (candidates anonymized and shuffled per judge); ranks are summed;
a revision competes against its own parent, so the field never gets worse.

## Step 2 — bring the author the finalists

From `audits/jacket/vol<N>/<run>/finalists.md`: each finalist in full (in a ```text
fence, asterisks visible), its drafter and angle, the panel's strengths and
weaknesses, any warnings, and the round-by-round points. Then the ledger
(`tools/jacket_tournament.py --ledger`). **The author picks;** a choice in
conversation is not an edit to `meta-blurb.md`.

## Step 3 — record (only on the author's word)

1. `tools/jacket_tournament.py --pick <run-dir> <candidate-id>` — the ledger's pick count.
2. Write the chosen copy into `meta/meta-blurb.md` under the volume's heading, with a
   dated note; move the replaced copy and the runner-up finalists to
   `meta/meta-blurb-drafts.md`.
3. If the volume has a reader packet (`reviews/cold-read/volume-packets.toml`), update
   its blurb and re-stamp: `tools/lint_blurb.py --update`, then `tools/lint_blurb.py`.
4. Update the volume's jacket-promise table in `meta-plan-volume-arcs.md`.
5. Commit only when asked; the run folder goes in with it, paid spend in the message.

## Reading the ledger

Per drafter model: candidates entered, gate failures, promotions by round, finalists,
author picks, and mean points from each judge — `*` marks a judge of the same vendor,
the place self-preference would show. A model is a good fit when its drafts survive
rounds under judges of other vendors and the author picks them; judge it over several
runs, never one.
