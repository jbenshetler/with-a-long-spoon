---
name: wals-prose-scope
description: Classify prose changes by scope — cosmetic, local, echo, plant or revision, with a payoff chapter where one applies — so that staleness reports and fact-checkpoint re-mints reflect what a reader would actually miss, not just that a hash changed. Proposes a label per commit and chapter from the diff, its size and what later chapters lean on, then walks the non-trivial ones past the author one at a time and records the rulings as commit trailers or in audits/prose-scope.toml. Use when committing a prose edit (to propose its Prose-Scope trailer), when capture, cold-read or fact-checkpoint reports show "unlabelled" staleness, before a re-mint or a re-read, or when the author asks whether a change needs a re-read.
---

# wals-prose-scope — what does a reader miss?

A gate, a cold read or a fact checkpoint records the hash of the prose it read. A hash
says only "changed". The label says what kind of change it was, and the reports
(`tools/capture_dag.py`, `tools/cold_read_grounded.py`, `tools/fact_consensus.py
--if-needed`) act on it. Mechanics live in `tools/prose_scope.py`; the convention in
`CLAUDE.md` ("Label every prose commit"). **Propose; the author rules every label.**

## The kinds

| kind | the chapter's own reads | downstream reads | fact checkpoints |
|---|---|---|---|
| **cosmetic** | current | current | current |
| **local** | stale | current | current |
| **echo** | current | flagged, up to its payoff | current |
| **plant** | current | flagged, up to its payoff | flagged, if minted before the payoff |
| **revision** | stale | flagged | flagged |

A chapter takes its most serious label. An unlabelled commit or an uncommitted edit
counts as revision, and so does a chapter inserted after the artifact was written.

**Payoff (`→`).** An echo or plant may name the chapter where it pays off:
`Prose-Scope: plant (water-wings→rock)`, or `until = "rock"` in the toml. After the
payoff the reveal is on the page, so the seed stops counting. A checkpoint ck-ch<B>
needs it only if the payoff comes after B; a gate at chapter N only if N is at or before
the payoff.

## Deciding — ask in this order (worked cases from the 2026-12-20 rulings)

1. **Does a fact or event change?** Something now happens that didn't, a fact flips, or a
   date moves → **revision**. *Lesson*: Pace a long-time regular, not the teacher.
   *Sorority*: Randi pays for the heels. *Believe Me*: re-dated, new arrival paragraph.
   A change to who decides, at a volume close, is an event (*Nothing Underneath*).
2. **Is it wording, punctuation or a set detail, with nothing new known?** → **cosmetic**.
   Table wood, a weekday, question marks, a word cut. Punctuation can trip the sentence
   counter ("+1 sentence") and report a mismatch; that is an artifact, so say so.
3. **Is it a cut, a reorder or a swap?** Check whether anything later recalls what moved
   or went: `rg -n -i '<distinctive word>' scenes/` for later chapters. Nothing does →
   **local**. Examples: "a total fox" moved and recalled nowhere (*See You Later*); the froyo
   finished, a detail no later chapter mentions (*Tannin*); cheese for salad, with the beat
   later chapters carry, the untouched bowl, unchanged (*Portion*); tightening passes (*The Bench*).
   **Size misleads:** *What to Wear* at 31% changed was a reorder, so local.
4. **Is it a small addition?** Find what it pays off: the chapter's triage note
   (`meta/meta-triage-<slug>.md`), the commit message, `rg` for the phrase in later
   chapters and in `meta/`.
   - The later chapter **carries the meaning itself**, so a reader there gets it without
     the seed → **local** (*Four*'s drawer: *The Usual* :143 says it outright; the author:
     "not enough to justify a re-read on its own") or **echo** (*Substitution*'s "They had
     been fine": *Not in Your Bed* states the realization itself).
   - The payoff **depends on the reader holding the seed** → **plant**, with `→payoff`
     when there is one (the TA age seed → *Rock*'s "Twenty-two").
   - A **rung** taken on an escalation ladder (the first written "love you") → **plant**,
     open-ended: it stays taken.
5. **Moved to another chapter** (a split): the new chapter counts as inserted on its own.
   Label the source chapter honestly; for *Outlier*, which lost its panel to *Cluster*,
   the author chose **revision**, which cost nothing once the insertion was counted.

When it is close, say what each label would flag ("revision here re-mints ck-ch030,
~$0.50") and let the author choose.

## Procedure

1. **Find what needs a label.**
   - Committing a prose edit: the diff in hand.
   - A backlog: for each artifact in question, `prose_scope.changed_since_file(slugs[:B],
     path)` lists the changed chapters with their labels; collect the `unlabelled` (commit,
     chapter) pairs. Size each one with the commit's own diff
     (`clean_at(slug, c~1)` against `clean_at(slug, c)`, then `diff_stats`).
2. **Read each diff** (`git show <c> -- scenes/<slug>.md`) and the commit message. Classify
   it by the questions above.
3. **Present.** Put the trivial rows (cosmetic; small cuts) in one table for a single yes.
   Walk every other row **one at a time**: the changed lines in a ```text fence, what later
   chapters do with it (with `file:line`), the proposed label and what it flags. Wait
   for the ruling before the next row. A question about a row is not a ruling.
4. **Record.**
   - New commits: a `Prose-Scope:` trailer per kind, limited to slugs where needed.
   - Past commits: an entry in `audits/prose-scope.toml` (`commit`, `slugs`, `scope`,
     optional `until`, `note`). Validate it with `python3 -c "import tomllib;
     tomllib.load(open('audits/prose-scope.toml','rb'))"`: an apostrophe inside a
     double-quoted note is fine, but a double quote is not.
5. **Verdicts, without spending.** Compute them with the functions: `affects_facts(a, B)`
   per checkpoint, `affects_after(a, N)` per gate, `own_read_current(a)`. **Never run
   `tools/fact_consensus.py --to B` without `--if-needed` to "check" a verdict.** Without
   that flag it builds, and its OpenRouter slots are paid. (On 2026-12-20 a test run
   spent $0.28 on a checkpoint the labels then kept.)
6. Re-mints and re-reads are separate steps. Paid lanes need the author's authorization
   for the run. Commit and push only when asked.
