# Capture/retention panel — SPEC (v1)

*Committed 2026-09-07. Measures **capture and retention** across the free-sample
stretch: persona-conditioned blind readers take the first four chapters
(`the-bench`, `standards`, `the-pointing-game`, `see-you-later`) sequentially
in one sitting, with a hard STOP/CONTINUE gate after each chapter. Purpose: find
where target readers would put the book down, before the sample goes public
(`meta-plan-free-sample.md`).*

## Instrument

Each read = one persona × one model × one arm, on the clean lanes (same
isolation as the authorship audit; `tools/capture_panel.py`). The reader gets
the core reader frame (`prompts/core.md`) + a persona block (`personas/*.md`)
as the ENTIRE system prompt, then [arm-dependent jacket +] the four chapters.
After each chapter: DECISION (STOP/CONTINUE), CAPTURE 0–10, ALMOST-STOPPED
(the exact moment, quoted — the actionable output even when they continue),
WHY in persona voice. A STOP ends the read (no later gates). Finishers answer
the conversion questions (would-pay at $9.99, mailing list, tell-a-friend
paragraph).

**Honesty mechanism:** models are completion-biased, so the frame weaponizes
the real economics — infinite free alternatives one click away; stopping is
the default; the book must earn each next chapter. Gradient (CAPTURE) and
ALMOST-STOPPED give signal even when outright stops are rare. Read the results
as a survival curve + ranked almost-stopped moments; single-read stops are
noise, convergent ones are findings (same convergence discipline as the
authorship audit).

## Personas (versioned in `personas/`; run header records SHA)

### Persona era 2 (author 2026-12-18)

The era-1 personas were written with knowledge of the book and drifted toward it: the reader defined by what bores her, and (in the author's words) optimizing toward the wrong metric. Era 2 personas are written **blind** — briefs that never mention the book, each run on gpt-5.6-sol and claude-opus-5-5 with no repo context, the pair merged by a third model — plus a blind HOW YOU READ paragraph that asks how the reader treats long interiority inside a charged scene (`personas/drafts/2026-12-18/`). Era-2 targets: `rom-grad-straight`, `rom-grad-bicurious`, `hetero-man`, and `fsog-refugee` (hand-written, author-approved: the chosen-ordinary-woman fantasy, play as the draw, nose-holding, "gray is fine"). Repel checks (jacket panel only): `romance-restless`, `dark-romance-control`. Era-2 gates live in their own persona directories and are **never compared with era-1 gates**; capture_delta's null must be rebuilt from era-2 test-retest pairs.

**Predictions recorded before the first era-2 run (author 2026-12-18):** the straight graduate STOPs at {{Tannin}} (ch6) or shortly after; the bi-curious graduate, the man and the fsog buyer continue, with the best scores from the fsog buyer. The man is expected to be a small segment (male explicit reading concentrates in fast, short, own-POV formats).

**Vol 1 result (2026-12-18, sol + deepseek, $0.60):** all four targets read ch1–26 except sol's `hetero-man`, STOP at {{Colors}} (ch20, CAPTURE 10, NEXT 2) over the strip hidden in Vee's dress ("a nonconsensual sexual claim on her body"). The straight graduate did not stop at {{Tannin}} (9–10); she reads Randi's want as triangle kink ("presenting her to her lover"), the bi-curious graduate as sapphic want (deepseek means 8.42 vs 8.81). The fsog buyer was the most critical on deepseek (6 at ch2, ch12, ch23), not the highest. Sol scores 9–10 throughout and barely discriminates; deepseek is the useful scale. ALMOST-STOPPED lines give line-anchored interiority and inventory signals (reflection laps, explain-after-show, montage and closet inventories).

**fsog-refugee is the era-2 persona (author 2026-12-19).** The hand-written buyer persona (with its blind HOW YOU READ) took the name `fsog-refugee`; the era-1 text is `personas/archive/fsog-refugee-v2.md`, and the era-1 fsog-refugee gates (carbon 72, kimi 4) and volume records left the tree (git keeps them, as with the 2026-09-26 retired-model erasure), so no era-2 run writes beside era-1 gates. Her era-2 gates were read as `fsog-refugee-buyer` (gate headers keep that name).

**Chat layout and direct Gemini — every lane, from its next chapter (author 2026-12-20).** `[capture].layout = "chat"`: each decade is sent as a conversation (turn 1 = the fact record, earlier reactions and the LEDGER folded at the boundary, then chapter B+1; then her own reply verbatim, the next chapter, and so on), so each call is the previous call plus two turns and providers' prompt caches bill the repeated prefix at their cached rate. Nothing after chapter N is ever in view. Measured on ch1–10 tests (`split-experiments/cache-*`, removed 2026-12-27; in git at `52a67df2`): cache reads deepseek 82%, ergo 83% (58% saved), muse-wonder 83% (65%), kimi 82% (little saving: its input is already cheap), helium 63–88% **only when called directly** (`[capture].gemini_route = "google"`, GEMINI_API_KEY; via OpenRouter, even pinned to Vertex, hits were sporadic; ch1–10 $0.44 billed). Ergo caches only at the end of a prompt (Bedrock), which only the chat layout can hit; the interleaved layout and an explicit breakpoint (both still selectable, `--layout`) did not. Scores run slightly lower: deepseek Vol 1 chat 8.42 vs 8.81 (−0.39, at the noise floor); the author accepts it as headroom. **A lane's switch point is visible in its gate headers (`layout chat`, `route google`); compare a lane with itself on one side of the switch only, and do not take a capture_delta across it.** Promoted chat-layout lanes: ergo `romantasy`, helium `romantasy`, kimi `sapphic-reader`, muse-wonder `lit-erotica` (ch1–10). Gemini lanes need GEMINI_API_KEY in the running shell (it lives in ~/.bashrc; launch with `bash -ic` from a non-interactive tool shell).

**Era-2 roster completed and default switched (author 2026-12-19).** Blind-generated (sol + opus, muse-wonder merges, blind HOW YOU READ): `sapphic-reader` (jacket secondary target since 2026-12-20, was don't-over-promise; replaces `queer-woman`), `dark-romance` (warn-off; replaces `dark-romance-control`), `lit-erotica` (from literary fiction; a check, not a target), `romantasy` (burned-out romantasy reader, author's curiosity). `relationship-first` retired. **`[capture].default_persona` is now `rom-grad-bicurious`**; all five default lanes read Vol 1–2 ($17.22 paid; no STOPs; means sol 9.87, sonnet 8.06, glm 8.93, flash 9.59, argon 9.46). **Every lane's low point is {{Cluster}} (ch36), with {{Kernel}} (ch41) close**: CAPTURE 6–9, NEXT 8–10, ALMOST-STOPPED none — working breathers, not stalls. `sapphic-reader` Vol 1–2 (deepseek 8.31, no STOP) read the Vol 1 jacket as promising sapphic content at ch1 ("the queerness lives entirely in the blurb"; "I came for the sapphic hunger") — evidence for the Vol 1 jacket. `romantasy` Vol 1 (deepseek 8.12, no STOP) never registered the cheating; she skims repeats and inventories. Convergent line catches across personas: ch7 "He wasn't gorgeous" (sapphic, romantasy), ch2 (fsog, romantasy, sapphic).

**Noise floor, measured (2026-12-18).** The fsog buyer got the blind HOW YOU READ paragraph (sol and opus drafts, muse-wonder merge; `personas/drafts/2026-12-18/fsog-buyer--read--*`), and her Vol 1 was re-read on deepseek with the old text as a retest. ch1–26 means: old 8.15, **old retest 8.58**, new 8.65. The identical persona drifted +0.42 (10 chapters up, 1 down; ch23 went 6 → 9); new vs retest +0.08, sign-flip p ≈ 0.81. The paragraph changed nothing measurable, and **one deepseek pass over a volume moves its mean about ±0.4 on its own**, so the persona-to-persona gaps in the Vol 1 result above (8.15–8.81, "the fsog buyer the most critical") are within noise. Read what repeats: chapters low in every run (her ch2, ch7) and ALMOST-STOPPED lines that converge across personas and models. A single hover that recovers inside a chapter scoring 9 in every run (her ch6, the freckles) is not a trim signal. The three reads are committed in order at the same path (old, retest, new); the first two share prompt-sha 0dcf24d08837 and are the first era-2 test-retest pairs. Her old Vol 2 gates were dropped from the tree with the third commit (git keeps them) pending a Vol 2 re-read.

**Predictions before the Vol 2 run (2026-12-18):** `romance-restless` (added as a capture lane for this test, deepseek only) STOPs by ch8 if cheating is her trigger, else at {{Four}}; the straight graduate strains at {{Four}} and {{Dancer}}, where Randi's want turns visibly toward Vee.


1. `romance-graduate` — outgrown spicy romance, won't give up the heat
   (primary vector, `meta-plan-distribution.md` §4).
2. `fsog-refugee` — wants the FSoG intensity with real consent and warmth
   (the crossover strategy, `meta-plan-pen-name.md`).
3. `consent-sensitive` — vigilant about predation-romanticizing; measures the
   **con-misread exposure** the docs flag for exactly these chapters (stays
   with dark content only if the book visibly knows what it's doing).
4. `dark-romance-control` — the WRONG reader ("wreck me with a bad man");
   should bounce. A book that captures her is failing the repel goal; her
   stops are successes.

## Arms

- `jacket` — Volume One jacket packet (`checkpoint_bundle.jacket_packet()`)
  precedes chapter one: the retail-sample funnel, with the designed
  complicated-love-not-a-con pre-framing in play.
- `cold` — chapters only: the Literotica-style funnel, no pre-framing.
  The delta between arms measures how much work the jacket actually does.

## Roster & scale

Full 8-model panel, paid lane author-authorized 2026-09-07 ("full panel
including paid"). 4 personas × 8 models × 2 arms = 64 reads. Personas are
simulations of readers, not readers — treat output as candidate signal for
authorial judgment, strongest where personas × models converge; the eventual
ground truth is the human test-reader cohort (`meta-plan-test-readers.md`).

## Run 1 results (2026-09-07 — 64 reads, full panel, both arms)

Survival (finished/8 · pay-yes · list-yes): romance-graduate jacket 8/8·8·8,
cold 8/8·8·7 · fsog-refugee jacket 8/8·8·8 (after one truncation re-run), cold
6/8·6·6 · consent-sensitive jacket 8/8·8·8, cold 8/8·7·5 · dark-romance-control
jacket 7/8·6·6, cold 5/8·3·3. **Six stops total**: 4 = control bouncing off
"safe Pace" in chs 1–2 (the filter working: "not the man I came here for");
2 = fsog-refugee **cold-arm only**, exiting chs 3–4 over Vee's uninformed /
Randi's managed consent — the premise, not the craft ("the third person's
consent is this far behind the couple's desire").

Key findings: (1) **the jacket is load-bearing for the FSoG refugee** — 8/8
with pre-framing vs 6/8 cold; the Literotica funnel should carry framing that
does the jacket's permission-work (→ `meta-plan-free-sample.md`). (2) **The
2026-09-07 pointing-game irony cue is the panel's most-cited trust line** —
"He took the body's answer for the true one. He usually did." cited by ~23
reads as the reason fsog/consent readers stayed ("a loaded gun on the wall";
"the author's thumb on the scale, marking his epistemology as a habit, not
wisdom"). (3) **Ch 2 `standards` is the universal capture dip** (9→7→9→8
book-shape; the "did not cry" stillness cluster cited ~25×) — no target
reader stopped there; monitor, don't fix. (4) **Control leak is genuine
attraction, not misread**: the 9 finishing controls stayed for Randi-as-
predator / daylight grooming ("my exact kink wearing a Sunday dress") —
a secondary audience the no-villain ending may later betray; keep them out of
targeting (already policy). Consent-sensitive persona granted trust
explicitly conditionally: the book reads as *knowing* — trust to be honored
downstream.

## Run 2 results (2026-09-07 — full-volume, two memory arms)

**Arms:** single-go perfect recall (4 models × 4 personas, `<persona>--volume.md`
+ `--volume-interview.md`) and the **capture DAG** (author-specified
cold-reader architecture: one run per chapter, reader-owned decade mints;
opus+sol × 4 personas; `dag/` trees + `--volume-dag.md` records).

- **Retention: the volume holds its target readers under realistic memory.**
  6/6 DAG target readers finished all 50 chapters; capture averages 7.3–8.9,
  DAG ≥ single-go almost everywhere. No convergent mid-book trough; the four
  scattered capture-5 gates are all **debrief/breather chapters** (What to
  Wear, Turned Up — "a debrief, not a scene"; hills-and-valleys; Made-Up) —
  convergent with the interviews' debrief-economy complaint. What re-arms a
  dipped reader is the con's continuity, never the romance.
- **The wrong-reader filter works better in the realistic instrument:** both
  DAG dark-romance controls stopped at ch 2 (vs mostly coasting to the Randi
  payoff under single-go perfect recall). Genre mismatch, not craft failure.
- **Comeuppance (interviews, tiered funnel):** 2/16 raised it unprompted at
  T1, 13/16 named it as debt at T2; Claude readers reframe at T3 ("convicted,
  not sentenced"), GPT readers stay bothered; **15/15 finishers still buy Book
  Two — as creditors**, with a universal tripwire: a second volume with Pace
  unbilled triggers loud exit and retroactive condemnation. The debt is a
  **Book Two design question, not a Vol 1 revision question**. Secondary T2
  inventory: Cassie owed an acting scene (2 readers); debrief density; more
  mass in the un-enchanted world (Kayla/Meg).
- **The mints confirm the thesis mechanism on readers:** trust-ledgers drift
  exactly as designed (tenderness trusted more *and* read as instrument;
  ck-050: "his hand reaching in place of the word now reads as the
  withholding it is"), and the FSoG reader's recurring fade — "I keep having
  to remind myself Pace and Randi are already a couple… which is, I suspect,
  exactly the trick being played on me too" — is the configuration receding
  in reader memory, i.e., the book's con working at the reader level.
- **Echo-economy flags from "what's fading"** (real production signals): the
  nude photo — "a gun on the mantel I haven't heard fire; I've half-lost
  track of it and I want to know if the book has too" — and Pace's real name
  "barely held — it hasn't mattered in chapters." Long-gap plants may want
  refresher beats; author's call.

## Prose revision traced to this instrument (2026-09-08)

`we-find-out` (ch 32) consent mechanics revised on the Sol consent-sensitive
DAG reader's flag ("silently expands the bargain… converts a constrained nod
into permission"): Vee now initiates the game (kiss + swat + "You want to play
that?"), a steady-nod check gates the penetration threshold ("Her breath was
not steady, but the nod was"), a quiet verbal check gates bare-bottom ("Do you
want to keep going?"), and the false bet-expansion is replaced by an open
request received as power ("Slow." / "For me." → "It was hers now, give or
keep, and she loved it."). The three "Uh-huh"s now descend in register
(laughing → wordless-steady → smaller). Future full-volume runs should watch
whether the ch-32 flag clears.

## Prose revision traced to this instrument (2026-09-08, second)

`famished` (ch 18) intercourse extended from one compressed paragraph to a
fully rendered act, on two DAG flags: Sol romance-graduate ("penetration
rendered rather than dissolved into impressionistic language. The book nearly
lost goodwill by skipping the physical center") and Sol consent-sensitive
("the chapter's coy blur skips… an actual check-in at precisely the point
where this book's whole moral architecture says specificity matters" — the
pull is now rendered, so the choosing is legible at the threshold). Male-finish
rendering rule amended alongside (`meta-note-tender-relief.md` §6, author
ruling: his undoing is her payoff).

**Re-read (6 gates, opus+sol × 3 target personas, controls excluded):** all
CONTINUE; captures 9/9/8 → 9/9/8 (opus) and 9/10/9 → 10/10/9 (sol). Both
prior complaints cleared — Sol rg: "delivered the explicit payoff without
sacrificing a molecule of the psychological specificity that made me want it"
(10, first ch18 none-almost-stopped from that reader). **New convergent flag
(both Sol readers, born of the rendered finish):** no visible contraception /
safer-sex beat — "unprotected penetration and ejaculation without any visible
conversation is a glaring consent-and-safety hole, and the next chapter needs
to prove the book knows that." Canon is silent on contraception volume-wide;
**author ruling 2026-09-08: stays silent ("no condoms, ignore it")** —
rationale and do-not-re-flag guard in `meta-triage-famished.md`.

## Prose revision traced to this instrument (2026-09-08, third)

`peekaboo` (ch 21) sex extended from the threshold cut ("nothing left for
either of them to decide" → "After") to a fully rendered sequence — standing
entry in the gown, the wait-the-dress pause played live as farce (the
disentangle, "Ow. Don't point down.", "a lot of you covered in a lot of me,"
the twitch rule-of-three), the finger-clean (ruled below the taste ladder —
`meta-condensed-peekaboo.md`), the sun-porch re-hang, the joined carry to the
bed, rendered finish. Author-designed choreography; flags it answers: Sol rg
"second time the book… closed the curtain / penetration lives behind frosted
glass" and two readers quoting the ellipsis line itself as ALMOST-STOPPED.

**Re-read (6 gates, opus+sol × 3 target personas):** all CONTINUE; captures
7/9/8 → **9**/9/8 (opus) and 9/9/9 → **10**/9/9 (sol). The ellipsis
almost-stoppeds are gone (five of six now "none"). Sol consent-sensitive
re-flags contraception — settled, left standing per the 2026-09-08 ruling
(`meta-triage-famished.md`); expected persona behavior, not a new finding.
Minor: opus rg felt the standing fumble "running long" until "Ow. Don't
point down" landed — noted, no action.

**Instrument amendment (2026-09-08):** all four reader prompts (`core.md`,
`core-chapter.md`, `core-volume.md`, `funnel.md`) now carry a
genre-convention note directing readers not to raise contraception / safer
sex / STI-pregnancy risk ("nobody in a novel can get pregnant or sick") —
implements the author's stays-silent ruling at the instrument level so the
settled flag stops recurring in future gates. Prompt SHAs change from here;
gates minted before this date were run without the note.

## Prose revision traced to this instrument (2026-09-08, fourth)

`recognized-method` (ch 29) Sunday sex extended from the kitchen-exit cut to a
rendered scene; design = *her cover story over his witness* (she runs it all to
paper over the look he caught; his palm covers the swat's print and holds; her
objectless *"Please"*). Answers Sol rg's "I actually swore… I am becoming
suspicious that this book likes approaching explicitness more than delivering
it." **Saturday's reunion fade (":65 the night took her under") left standing
by author ruling** — the apology movement's landing; the chapter's engine is
the kitchen.

**Re-read (6 gates):** all CONTINUE; captures 9/8/8 → **9/9/9** (opus) and
8/9/9 → **10**/9/9 (sol). Sol rg: "This gave me the explicitness the first sex
scene withheld and made the heat inseparable from Vee's interior life."
**New convergent flag (both Sol readers): "He didn't ask. He didn't say one
word."** read as a consent gap — *and both credit the book for knowing it*
("the chapter clearly marks the moment as unresolved"; "the prose refuses to
pretend those are the same thing"). No action: the silence is the architecture
(nobody names it here — {{The Practice Room}} extraction and {{We Find Out}}'s
naming both require it), and fsog's stated condition ("an explicit
conversation before he acts on this discovery again") is exactly what ch32
delivers three chapters later. Hover, not bounce — track it, don't fix it.

**Contraception-note amendment verified:** zero contraception/STI mentions
across all six gates (first run with the amended prompts).

## famished ch18 — second pass + flag→fix→re-measure (2026-09-09)

The first extension fixed the blur but stayed brief. Second pass added the
duration the chapter's center needs (held stillness, long middle, the
**witness** as the PIV-specific shame occasion, restraint ending on the page).
Panel scope widened: the DAG now has **four** models — `claude-fable-5` and
`gpt-5.5` full-volume readers arrived from the remote — so ch18 has 15
reader combinations, not 7.

**Run A (15 attempted, 11 completed).** All four `claude-fable-5` readers
failed on subscription quota ("You've reached your Fable limit"); their gates
were restored from git unchanged. Of the 11: all CONTINUE, three up
(gpt-5.5 consent-sensitive 9→10, sol romance-graduate 9→10, opus control
5→6), none down. **New convergent flag, on the new prose:** both Sol readers
independently quoted *"past where she was accustomed to being asked, her body
making room because he was already there and had never once been in doubt"* —
"he took before asking and then read her body as permission."

**Fix + Run B (11 re-run).** Asking moved to her body; his certainty cut; the
single-stroke entry replaced with a rocked one and the size coding stripped.
**Flag cleared: no gate quotes the clause.** Sol consent-sensitive 9→10 with
ALMOST-STOPPED *none*; Sol fsog-refugee now reads him the opposite way
("Pace's dominance attentive to her answer"). Two benign downticks: gpt-5.5
consent-sensitive 10→9, its almost-stopped moving off the bed onto his
control of pacing/information; opus dark-romance-control 6→5, the wrong
reader drifting back toward the exit ("the promise of teeth, not teeth") —
the repel arm recovering from the previous run's pull-in.

Incidental: opus fsog-refugee's near-flinch was the **repeated *floozie*** in
the kitchen kiss — a second model on the density gpt-5.6-sol noted in cold
read. Not actioned; the four-strike count is the designed loop
(`meta-triage-famished.md`).

## Reading a capture dip — standing rule (author ruling 2026-09-10)

**CAPTURE measures arousal and pull, not quality.** This book varies heat by
*kind*, so its breather chapters are designed to run lower — sustained tension
is exhausting and the rest beats are what make the risers land. **Lower
engagement in a breather is design, not failure**, and must not be triaged as a
weak chapter. A uniform 9 across fifty chapters would be the actual warning
sign: it would mean the breathers aren't breathing.

**A dip is a finding only if it shows one of:**
1. **No rebound** — the next chapter doesn't recover (or the decline compounds).
2. **Trust drop, not arousal drop** — the reader's confidence in the book falls,
   not merely their heat. Read the WHY, not the number.
3. **A real ALMOST-STOPPED** — an exit moment, not impatience ("not that I'd
   quit" is appetite, and appetite is the engine working).
4. **It lands in the free sample (ch1–4)**, where no goodwill is banked yet.

**Measured baseline (glm-5.3 full volume, 2026-09-10).** Target-reader baseline
**8.37**; deepest dips ~2 points (`what-to-wear`, `not-in-your-bed` 6.33;
`water-wings`, `hills-and-valleys` 6.67), every one rebounding +1.67 to +2.67
the following chapter. No target reader fell below 6 anywhere in the volume.
Readers frame these as earned: *"the heat chapters have banked enough trust that
I'll happily take a breath"*; *"'Listen to you' did more for the love story than
a sex scene would have"*; *"a quiet chapter that's actually load-bearing."*

**The adjacent-dip stretches ch6–7 and ch12–13 were checked and cleared.** Six
of seven target gates report ALMOST-STOPPED *none*; the exception disqualifies
itself ("not that I'd quit"). Floor 6, immediate rebound both times (ch8 8/9/9,
ch14 9/9/8). Meanwhile the **control** craters to 4–5 across exactly those
chapters — the wrong reader repelled by the courtship where target readers stay
engaged, which is the filter working. Both stretches sit inside ch5–17, the
volume's longest heat-free run before `famished`; ch11 `leave-no-trace` scores a
**10** between them, so the stretch is building appetite, not sagging.

## Reading a complaint against a high score — the dip rule's inverse (recorded 2026-09-12, at author request)

The dip rule above handles low scores. This handles the opposite and more common
case: a reader who scores a chapter 9 or 10 **and files a complaint anyway.**

**The score sets urgency, never validity.** CAPTURE and NEXT measure pull; a
complaint is content. A 10 does not mean defect-free — it means the defect did not
cost the page. The instrument only measures the first claim, so a high score never
clears a flagged line.

**1. Classify before weighing.** Four kinds, opposite handling:

- **Appetite** — *"I'm keen for the Randi fallout, not another Pace worship
  crawl."* The engine working. Reads like a complaint, is a receipt. Never fix.
- **Craft** — *"ran the same gear nine times in a row"*; *"the kiss-and-feed
  rhythm started to feel procedural."* Actionable at any score.
- **Trust** — *"for one line the book asked me to just melt at the romance of it,
  clean, and I nearly…"* Highest priority regardless of score: the thesis is at
  risk, not a sentence.
- **Self-disqualifying** — *"not that I'd quit,"* or a complaint whose own WHY
  converts it to dread. `gpt-5.5 · consent-sensitive` quoted {{Still Life}}'s new
  last line as her closest-to-leaving moment, then explained it as *"the whole
  beautiful scene feels like a held breath, because secrecy is no longer just
  around Vee"* — the engine, not a defect.

**2. Weight by convergence, not by the attached score.** Three readers on one line
at 10/10 beats one reader at 5. Cross-**model** convergence outranks
cross-persona: personas share a prompt, models don't.

**3. Correct for lane before reading severity.** `gpt-5.6-sol` runs ~2.1 points
above `claude-opus-4-8` on identical prose and reports `ALMOST-STOPPED: none` most
of the time, so **sol complaining at all outranks opus complaining**, even though
opus's number looks worse. A grumble from a generous lane is the louder signal.

**3a. The author's read of the lanes (author ruling 2026-10-31).** `gemini-4-argon`
reads closest to the author's own read of chapters. `gpt-5.6-sol` is a fair reader.
`gemini-3.8-flash` is a cheerleader — its praise carries little signal. The Anthropic
models read as readers who wouldn't pick up this kind of book; weigh their complaints
about appetite and register accordingly (craft and trust complaints still count).

**3b. Re-read significance: run `tools/capture_delta.py --chapter N` (author rulings
2026-10-31, revised 2026-11-01).** A ±1 move on one (model, persona) lane is noise; the
question is whether the panel moved more than chance allows, and chance is MEASURED: git
holds 370 test-retest pairs (same gate, same prose-sha, same prompt-sha), and drift depends
on the old score (from 10 a lane drops ~1 re-read in 4 by chance; from 8 it rises ~1 in 3;
regression to the mean plus the ceiling). The tool conditions each lane's null on its old
score and model (shrunk toward the pool), and reports: the **exact test** (per-lane nulls
convolved; one-sided p-value; verdict improved / held against expected slippage / dropped /
noise, α = 0.05), a **grid posterior** (the probability the edit improved the chapter and the effect in points per lane,
90% interval), a **bootstrap band** on the p-value over resampled null pairs, and a **model-clustered**
check (personas are not independent). First reads and lanes not re-read are excluded.
Reactions are listed, not scored; rule 3a's lane weighting is a separate read and never
mixed into the numbers. The earlier paired t-test is retired: it ignored the baseline and
got ch36 wrong (called noise; the exact test gives p = 0.011, the panel held a near-ceiling
chapter against expected slippage). Worked results 2026-11-01: ch56 first arrival edit
improved (p < 0.001, probability improved 0.98); its revision −3 against an expected −2.0 is noise
(p = 0.36); ch45 and ch46 plants, noise.

**4. An ALMOST-STOPPED attached to a high score is the single most valuable datum
the instrument produces** — no survivorship bias: the book held the reader
completely and still nearly lost her, at a line she will quote. Five readers
quoting *"Would you tell me, when you touch yourself thinking of me?"* while
scoring {{Grace}} a 9 matters more than any of the 9s.

**5. Only then use the score, for sequencing.** Same complaint at 10 = real, no
revenue at risk, fix it next time you're in the file. At 6 = fix before
publication. Anywhere in ch1–4 = fix now; no goodwill is banked.

**The inversion worth internalizing: a 10 with no complaint is the least
informative gate available.** Sol's four 10/10s on {{Still Life}} said only "didn't
lose her"; every usable finding that day came from the lane with the worst
numbers. That is the standing argument for keeping opus on the panel despite it
dragging every average down — and for reading a lane that stops complaining as a
lane that has stopped being useful.

**Structural corollary — capture silence is not craft clearance.** Complaints
harvested here should be triaged by the **cold-read** lane's standards, not this
lane's; the scores are capture data, the complaints are craft findings that
arrived in a capture wrapper. {{Grace}} is the proof: `consent-sensitive` — the
instrument built for exactly that problem — never flagged the un-asked
penetration in either version, while `gpt-5.6-sol`'s *cold* read caught it
cleanly and drove the revision. A chapter that the capture panel loves may still
be owed a cold read.

## Instrument revision + read-out discipline (author ruling 2026-09-11)

Prompted by the question of whether the breather drops were a misconfigured
instrument. Diagnosis from the full corpus (1,161 gates, 24 readers, ch1–68):
the readers are reporting **accurately** — nearly every dip gate volunteers the
design read in its own WHY with `ALMOST-STOPPED: none` (*"the quiet chapters are
load-bearing"*; *"I'd sit through ten of these chapters to get to that dinner"*;
*"a breather chapter with none of what I read for, but it's laying the table"*).
The problem was **single-channel measurement**, not persona error: CAPTURE asks
only *how hard did this chapter pull you*, so a table-setter's honest answer is
5–6 and the forward commitment the reader keeps volunteering has nowhere to be
recorded. `claude-opus-4-8·consent-sensitive` scored ch28 a **5** while writing
*"which is exactly why I turn the page."*

**Three findings that outrank the dips.**

1. **Lane offset dwarfs chapter effect.** Same persona, same prose, same prompt:
   `gpt-5.6-sol·queer-woman` mean **9.01** (floor 7 over 68 chapters) vs
   `claude-opus-4-8·queer-woman` mean **6.88** (floor 4). A **2.1-point** lane
   difference, larger than any chapter's deviation. **Raw CAPTURE is not
   comparable across lanes** — compare a reader only against her own mean.
2. **Not length, though length is confounded with it.** CAPTURE correlates
   **+0.44** with chapter word count across every reader, and the dips are the
   short chapters. But `{{Gone}}` (1,002 w) scores **9.2** and `{{Believe Me}}`
   (1,341 w) scores **9.3** — the two highest in the volume. Short-and-quiet
   dips; short-and-charged does not. The instrument does not penalize brevity.
3. **The actionable unit is the RUN, not the chapter.** Every reader complaint
   names run *length* as the limit, never the individual quiet chapter: *"two
   quiet chapters is my limit"*; *"I've now had four warm chapters running"*;
   *"three quiet chapters circling the same withheld word is right at my
   limit."* Nobody objects to a breather. They object to the third one.

**Change 1 — `NEXT` added to the gate block (additive).** `prompts/core-chapter.md`,
`core.md`, `core-volume.md` now ask, after CAPTURE: `NEXT: <0–10, how much you
want the next chapter right now>`, with an explicit instruction that the two
diverge **in both directions** (a quiet chapter can leave you keen; a hot one
can leave you tired of a pattern) and must not be averaged toward each other —
the both-directions framing is what keeps this from coaching leniency. The
discriminating signature: **low CAPTURE + high NEXT = a working breather; low +
low = a stall.**

CAPTURE keeps its name deliberately, so the existing 1,161-gate series stays
comparable. **No re-read or re-mint is forced:** `capture_dag.run_reader` skips
existing gates and checkpoints by *file existence* (`capture_dag.py:153,167`);
the `prompt-sha` in each header is provenance only and is never compared. Gates
minted before this change simply carry no NEXT, and `capture_stats.py` prints
`—` for them. Mixed-format gates are safe in mints too — `core-mint.md` reads
gate notes as prose and parses no fields.

**Change 2 — personas given the pacing habits of their own shelf.** The persona
docs were pure *appetite* (what she wants, what makes her leave) with nothing
about **structure**, so all five reacted to a breather identically — as "none of
what I read for" — when a literary reader and a KU binge reader in fact have
opposite habits. Added, in each voice: `romance-graduate` reads shape from
hundreds of books, knows a bridge chapter and doesn't resent one, notices the
*second* in a row, and has never read a two-page chapter so has no habits for
it; `fsog-refugee` reads in long sittings and measures patience in chapters
rather than pages, tracking how long since the two of them were alone in a room;
`consent-sensitive` does her *best* reading in the lulls (framing shows plainest
with no heat to hide inside) and is lost instead by unexamined warmth;
`dark-romance-control` reads fast and forward, and a quiet chapter is an
off-ramp; `queer-woman` has no quarrel with stillness but keeps **stillness and
deferral apart**, and does not charge impatience about the second to the first.
This is a *fidelity* fix, not leniency — it should make run complaints sharper
and single-breather noise quieter.

**Change 3 — read-out discipline, enforced by `tools/capture_stats.py`.**
Replaces ad-hoc analysis. It reports per-reader mean/sd/floor (labeled
*lane-relative, do not compare*), per-chapter mean CAPTURE **and mean z against
each reader's own distribution**, mean NEXT where present, and detects runs of
consecutive below-own-average chapters — flagging LENGTH ≥3, DEPTH ≤ −1.5,
target-reader exits, sagging NEXT, no measurable rebound, and free-sample
position. `dark-romance-control` exits are tagged and excluded from the exit
count: she is the WRONG reader and her exits are the filter working.
`--chapters 52-55` zooms a stretch with the WHY text attached.

Standing rules: **(a)** use z, never raw scores, for any cross-lane or
cross-chapter comparison; **(b)** a breather with `ALMOST-STOPPED: none` is
healthy per the 2026-09-10 ruling above; **(c)** triage stretches of 3+, not
single dips.

**A run needs a deadband** (author correction 2026-09-11, `--deadband`, default
0.35z). A bare `z < 0` test recruits chapters sitting *at* baseline into a run
and inflates its length. `{{Missed a Spot}}` (z **−0.11**, raw 7/8/9, every gate
enthusiastic — *"the one thing I've been waiting the whole book to see done
right"*; *"I am exhilarated by her appetite"*) was padding a 2-chapter softness
into a reported 4-chapter stretch, and its two flagged exits are dread rather
than off-ramps (*"Randi would know what to make of it"*). **A chapter within
±0.35z of its readers' own mean is at baseline, and baseline breaks a run.**
Deep-but-isolated chapters are reported separately as SOLO DIPS, judged by
rebound rather than length.

**Runs in the drafted corpus, corrected** (z = mean deviation from own reader
average): ch6–7, ch9–10, ch12–13, ch19–20 (all 2-chapter, cleared above);
**ch40–41** (−0.65 → −1.05, rebound +1.76); **ch53–55** (3 chapters, −1.86/−1.77
at `unpacking`/`across`, rebound +2.75). ch35–37, ch47–48, ch52–55 and ch62–63
dissolve under the deadband — they were baseline chapters recruited by adjacency.
Solo dips, all healthy: ch16 `turned-up` (−1.13, rebound +2.01), ch28
`hills-and-valleys` (−1.65, +2.44), ch36 `not-in-your-bed` (−1.67, +1.35).

Note ch52–68 is measured by **`queer-woman` on three lanes only** — one persona,
so it is weaker evidence than Volume One's 20+ readers per chapter, and wants the
full panel before any structural change.

### Validation of the revision (2026-09-11, `romance-graduate` on Volume Two)

Ran the revised prompt + persona on `claude-opus-4-8`, `gpt-5.6-sol`, `gpt-5.5`,
`glm-5.3` from ch52 forward (a single-chapter smoke test at ch52 first; all four
lanes emitted a parsable NEXT).

**`NEXT` discriminates, and the tie at ch52 was not anchoring.** The
CAPTURE→NEXT gap scales with how much of a breather the chapter is:

| ch | title | CAPTURE | NEXT | gap |
|----|-------|---------|------|-----|
| 52 | `{{Missed a Spot}}` | 8.50 | 8.5 | 0.00 |
| 53 | `{{Back}}`          | 7.75 | 8.5 | +0.75 |
| 54 | `{{Unpacking}}`     | 6.25 | 7.5 | +1.25 |
| 55 | `{{Across}}`        | 6.00 | 8.5 | +2.50 |

On the charged chapter all four readers tied CAPTURE and NEXT exactly (7/7, 8/8,
9/9, 10/10) — a legitimate tie, since both answers are high. On the breathers
they separate, monotonically. **CAPTURE ranges 6.0–9.5 across ch52–68 while NEXT
never drops below 7.5** — the deepest-pull chapter in the volume (`across`,
opus CAPTURE **4**) carries NEXT **7**. That is the working-breather signature,
now measured rather than inferred from free text.

**Consequence for ch53–55.** The dip is *deeper* than `queer-woman` showed
(z −2.28 / −2.47 at `unpacking` / `across` vs −1.86 / −1.77) **and the retention
risk is nil.** Two independent channels now say the same thing the 2026-09-10
ruling asserted. No action on those chapters.

**Two inversions — a signal the single-channel instrument could not see.** On the
completed four-reader run, ch62 `{{Hangover}}` (CAPTURE 8.50 / NEXT 7.50) and ch64
`{{Still Life}}` (9.00 / 8.00) are the only chapters where NEXT falls a full point
*below* CAPTURE: they read hot and do not pull forward. Everywhere else in ch52–68
NEXT meets or exceeds CAPTURE. Worth watching as a pair, since they sit in the same
stretch — but note neither is a dip by CAPTURE, so no amount of re-reading the old
series would have surfaced them.

**End-of-draft dip:** ch67–68 (`{{Coming Due}}` −0.92, `{{Some of Mine}}` −1.38)
falls below baseline with **no rebound measurable** — the drafted corpus simply
ends. NEXT is 8.5 on both, so this is the draft edge rather than a finding; re-check
once ch69 exists.

**The persona pacing habits changed reader behavior.** Structural vocabulary
("bridge chapter", "quiet chapter", "breather", "third quiet chapter running",
"calm-before", "I can read the shape", skimming) per gate, `romance-graduate`
before vs after: opus 0.18 → **1.00**, glm 0.12 → **0.47**, and **sol and gpt-5.5
went from zero hits in 51 chapters to 0.33 and 0.29** — despite Volume One
containing plenty of breathers (`hills-and-valleys`, `not-in-your-bed`, `cropped`)
where they never reached for it. opus now counts the run out loud (*"Genuinely
the third quiet chapter running"*) and reports **skimming** at ch55, which is the
behavior the added text predicts; it reads a bridge as earned rather than as a
defect (*"A true bridge chapter that earned itself… I'm not tired; I'm leaning
in"*). Partly confounded by ch53–55 being more breather-dense than the Volume One
average, but the two zero-baseline lanes make content alone an insufficient
explanation.

**Run state:** all four readers complete through **ch68** with `ck-ch060` minted,
no STOPs. The ch53–55 run finishes at depth **−2.51** with the **largest rebound in
the corpus, +3.09 at `{{Covering}}`** — the gradient's payoff chapter. Two channels
and the rebound magnitude now agree that the stretch is setup cost, not sag.

## `dark-romance-control` retired from running (author ruling 2026-09-12)

**Do not run her again.** She is the WRONG reader — a book that captures her is
failing the repel goal, so her STOPs were the success condition, and she has
delivered it: `claude-opus-4-8` **STOPPED at ch021**, `gpt-5.6-sol` **STOPPED at
ch006**. The lanes that never stopped (`gpt-5.5`, `glm-5.3`, both parked at ch049)
sat permanently behind the rest of the panel, so every "catch the panel up to
chapter N" scope carried ~24 calls of control catch-up for signal already banked.

Enforced in `capture_dag.py`: removed from the default `PERSONAS`, listed in
`RETIRED_PERSONAS`, and a run that names her **exits with an error**. Reviving her
needs explicit author approval.

**2026-09-26 — her data erased from the tree (author ruling).** Her gates,
checkpoints and STOPPED markers under every `<model>/dag/dark-romance-control/`
were deleted, along with every other off-roster model's capture directory
(`claude-fable-5` was kept as history for a few hours, then erased with
`gpt-6-sol` later that day by author ruling). Git history holds the record;
`--assemble` can no longer rebuild her. The findings above stand as recorded.

**Rosters (same ruling).** The capture roster now lives ONLY in
`reviews/cold-read/ensemble-config.toml` under `[capture]`, next to the cold-read
`[panel]`. `capture_dag.py` refuses a model that is not listed there and needs
`--allow-retired` for one in `[capture].retired`. Print the live rosters with
`tools/cold_read_config.py`. This SPEC and the skill docs describe lanes and
policy; they do not enumerate models.

The default panel is now the three target readers: `romance-graduate`,
`fsog-refugee`, `consent-sensitive`. `queer-woman` remains opt-in.
*(Superseded twice: `consent-sensitive` moved to on request 2026-09-27, and the
default dropped to two readers 2026-10-10 — see the ruling at the end of this file.)*

## Vendor comparison for the DAG lane (2026-09-10)

`capture_dag.make_agent` previously handled only the claude and codex lanes —
every OpenRouter model fell through to codex, so the paid models could never run
the capture DAG. An **OpenRouter branch** is now wired in (`OPENROUTER_MODELS`,
`OR_MAX_OUTPUT=16000`, `OR_TIMEOUT=900`), effort `low`.

Measured per-reader volume: **1.47M input tokens** for a full volume (1.22M in
the 50 chapter packets + 251k in the 5 decade mints); visible output only ~70k
(gates ~1,034 tok, checkpoints ~3,607). Input is ~95% of spend, so input rate
dominates. Four-persona volume at moderate reasoning: **gemini-3.8-flash ~$7.5,
glm-5.3 ~$8.8, kimi-k3 ~$24**. For contrast the **Fable subscription lane could
not complete four reads of one chapter** ("You've reached your Fable limit").

**Verdict: glm-5.3 is the DAG workhorse.**
- **Reliability.** GLM: 200 gates + 20 mints, zero malformed responses.
  Gemini-3.8-flash: **2 malformed gates in 20 chapters (~10%)**, at ch07 and
  ch19 — not refusal or context overflow (a diagnostic re-call handled the same
  35k packet cleanly), just intermittent formatting. A malformed gate aborts the
  whole reader, so this needs manual resumes at ~10% of chapters.
- **Discrimination.** Same persona, same 20 chapters: GLM mean 8.16, sd 1.09,
  range 6–10; Gemini mean 8.94, sd 0.78, **floor 8**. A reader that never drops
  below 8 cannot tell you where the book loses people.
- **Long context is fine for both** — the recurring 40k-class packets (max
  45,195 tok) caused no degradation; Gemini's ck-ch010 was the richest of the
  three. The flash-tier worry did not materialize on memory quality.

**Caveat — STOP behavior is model-specific.** GLM's dark-romance-control read all
50 chapters, where opus's stopped at ch20 and sol's at ch6. It still *registered*
the repulsion (mean 7.56 vs ~8.37 for targets, the only persona hitting 4s and
5s, lows exactly on the courtship/campus chapters). Compare controls on their
**capture curves**, not on whether they quit.

## Fifth persona — `queer-woman` (added 2026-09-10)

`personas/queer-woman.md`. **Selectable, not in the default panel** — a bare
`capture_dag.py` run still executes only the original four, so nobody silently
opens a fresh 50-chapter read on a subscription lane; opt in with
`--personas queer-woman`.

**Why she exists.** Vol 1's queer content is entirely oblique — Randi's want for
Vee is on the page from ch3 (the *"taste another woman"* orgasm, the bare
*"Yes"*), plus the goodbye-kiss staircase, the glaze on the lip, and the ch49
scent beat — while **Vee never once cognizes attraction to a woman**; the gates
are Vol 2/3. So she tests the *setup*, and above all the risk canon already
guards against in `meta-note-taste-thread.md`: that Vee's queer arc, being
engineered by two people with a plan, reads as **desire installed in her rather
than hers** (the conversion-narrative shape). Secondary: whether Randi, the one
character with queer desire, reads as the predatory-queer type.

**Design rule — keep her experiential.** Never ask a persona to assess
representation; the moment a reader is invited to *evaluate*, models drop out of
reader register into critic register and return a diversity audit instead of a
felt read. Ask *did you see it before she did / did you want it / did it feel
like hers*. Her wariness is written as **had, not performed**, and she is
explicitly able to be turned on by something she has reservations about.

**Run 1 (2026-09-10, opus + sol + glm, full volume).** All three finished 50/50,
no failures. **The persona is the most model-split we have measured** — sol
8.90 (7–10), glm 8.34 (7–9), **opus 6.82 (4–9)**, the last running 1.5 points
under its own romance-graduate and posting the lowest target-reader scores in
the corpus. One model alone would have reported either delight or bare
survival; identity personas *require* the cross-vendor panel.

**Finding — the tripwire clears: her desire is hers, convergent across all
three.** Sol's ck-050 on the ch50 coat: *"Randi supplied the proposition, but
Vee possessed it: chose her face, chose her shoes, touched herself, denied
herself, drove out, opened the coat… Her desire was not installed."* GLM
independently: *"the mirror scene was all Vee: her own hands… stopping
unfinished because 'it was not hers to finish.'"* Opus held the question as its
standing test — *"the line I've stood on the whole book: hers underneath or
installed"* — and ends holding both readings, which is the designed
irresolution, not a failure.

**Finding — what thins her is Pace, not the queer content.** Opus's lows are the
breather chapters and the complaint is consistent: ch40 *"runs entirely on the
couple I'm least invested in and on Pace's technique-as-love, which I've had my
fill of"*; ch35 *"a lull built entirely to make me love the man I refuse to
trust."* She stays for Randi. The volume's Pace-heavy stretches are where this
reader thins — not the almost-and-never fatigue that was expected.

**Next.** The real gates are Vol 2/3 ({{Missed a Spot}}, {{Boyfriend}}'s *"I'm
not gay"*, {{First Taste}}, the threesome). Re-run her against Vol 2 when that
draft exists; this run is the baseline.

## Cleanup EXECUTED 2026-09-08 (author-confirmed)

Deleted per the plan below: `dag-v1-terse/` trees and all single-go
`<persona>--volume.md` files. Kept: funnel interviews, 4-chapter run-1
outputs. `--volume-dag.md` records re-assembled from the v2 gates including
the final ch-32. (Deleted material remains in git history.)

## ~~Pending~~ cleanup plan (author, 2026-09-07 — executed above)

The first full-volume round is superseded: the single-go arm compressed 50
chapters of reaction into one output per reader, and the DAG v1 gates were
spec'd too terse. **After the `capture-dag-v2-rich` runs complete and are
verified:** delete `<model>/dag-v1-terse/` trees, the stale v1-assembled
`<persona>--volume-dag.md` records (re-assemble from v2), and the single-go
`<persona>--volume.md` files. **Keep:** the `--volume-interview.md` funnel
interviews (the comeuppance evidence — their findings and the run-2 numbers
above stay recorded in this SPEC even after their source records go), and the
4-chapter run-1 outputs. Do not execute before author confirmation on the day.

## Lane-blindness verification (canary probes, 2026-09-07)

Both lanes probed empirically with test-probe system prompts asking for an
exhaustive inventory of visible context. **No global `~/.codex/AGENTS.md` or
`~/.claude/CLAUDE.md` exists on this machine.** Codex lane (Sol/GPT-5.5):
clean — sandbox/tooling scaffolding only; no user identity, no project files,
no book information. Claude lane (Fable/Opus): **no project CLAUDE.md, no
memory, no repo skills, no book content** — but the CLI injects harness
scaffolding (tool/agent/global-skill lists, current date) **and the account
userEmail (`jeff.benshetler@gmail.com`)**. That email is the one boundary
leak: identity metadata, not book content, and it is a longstanding property
of the entire clean lane (same invocation as the cold-read corpus, author
ruling 2026-08-22) — documented here rather than silently accepted. Readers
receive nothing else beyond the packet the harness builds.

`reviews/capture-panel/<model-id>/<persona>--<arm>.md`. Not indexed by `na.py`
(no `## Reader reaction` section — instrument output, not a cold read).

## ALMOST-STOPPED base rates — correction to rule 4 (measured 2026-09-14, author-approved)

Measured across **all 1,407 DAG gates on disk**: 41% quote a moment, 59% say
`none`. Two facts follow, and they cut in opposite directions.

**The field is real signal.** The quoted-rate falls monotonically with the score
over the whole range — it is not readers dutifully filling in a box:

| CAPTURE | 2–3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|
| % quoting a moment | 100 | 93 | 76 | 60 | 46 | 40 | 38 | 24 |

Mean CAPTURE is **7.95** where a moment was quoted against **8.47** where the
reader said none. The gradient is clean across 1,407 samples; the instrument is
measuring something.

**But the absolute rate is model temperament, not the book.** Same prose, same
personas, same prompt:

| model | quoted | n |
|---|---|---|
| `claude-opus-4-8` | **54%** | 301 |
| `gpt-5.5` | 52% | 260 |
| `claude-fable-5` | 38% | 200 |
| `glm-5.3` | 33% | 329 |
| `gpt-5.6-sol` | **31%** | 286 |

A 23-point spread. (`claude-opus-5`, `kimi-k3`, `gemini-3.8-flash` are n≤23 —
too small to rank; recheck once they have volume.)

### What changes

- **Never compare raw ALMOST-STOPPED counts across models.** This is the same
  disease as the ~2.1-point CAPTURE lane offset in rule 3, and proportionally
  worse. "Four of twelve lanes flagged it" is meaningless if three of the four
  are `claude-opus-4-8`, whose base rate is 54%. **Read each model against its
  own base rate above**, never against the others.
- **Rule 3 is confirmed and now quantified.** Silence from `gpt-5.6-sol` (31%)
  is evidence; silence from `claude-opus-4-8` (54%) is barely evidence. A sol
  flag is worth roughly 1.7 opus flags on frequency alone, before the
  2.1-point score offset is applied.
- **Rule 4 is NARROWED.** As written — *"an ALMOST-STOPPED attached to a high
  score is the single most valuable datum the instrument produces"* — it
  over-claims. **38% of CAPTURE-9 gates carry one, against a 41% corpus base
  rate**, so a flag at 9 is statistically unremarkable. Only at **10** (24%)
  does a lone flag start to carry weight on its own.

  **The surviving form: a high-score ALMOST-STOPPED is a finding when it is
  CONVERGENT ACROSS MODELS, not when it is singular.** Rule 4's own worked
  example already satisfies this — five readers quoting the same {{Grace}} line
  at 9 was always convergence, never a lone 9. The rule was stated broader than
  the evidence it was drawn from. Do not act on one reader's flag at 9 because
  the score is high; look for a second vendor first.

Worked case, same day: `claude-opus-5` flagging {{The Bench}}'s appraisal 4/4 was
*suggestive* — four personas share a prompt, and opus-5 had n=4 with no
established base rate. It became a **finding** only when `claude-opus-4-8` and
`glm-5.3` landed independently nearby. Four personas on one model is one
vendor's opinion, however unanimous.

### Most quoted moments are hover-and-resolve, not near-misses (measured 2026-09-25)

The section above corrects *comparing counts across models*. This corrects what
the count **is**. They compound: the `exits` column is both incomparable across
lanes and, within a lane, mostly not counting what its name says.

**ALMOST-STOPPED is a LOCATION. The WHY carries the VERDICT.** The field records
where a reader's attention snagged; whether the snag survived is in the next
field. Reading the field alone inverts the meaning of the commonest case. The
worked example is `peekaboo` (ch021), `claude-fable-5`·consent-sensitive:

    ALMOST-STOPPED: "...It just felt like what she was for." — I hovered there,
                    checking whether the book knew what it had just said.
    WHY:            It knew — ... "getting away with something" closes the
                    chapter with the irony fully loaded.

That reader is reporting that the chapter **passed a test she set it**. Counted
as an exit, it reads as a defect. `claude-opus-4-8` on the same chapter shows
the identical shape: *"nearly tipped from tension into the book endorsing the
leash. It didn't, because 'getting away with something' hangs the irony out for
me to see."*

**How the two classes differ.** A hover-and-resolve is a fear that **the book
endorses** something, answered in the WHY — and readers phrase that answer in
unboundedly many ways (*"It doesn't want me to cheer"*, *"it scared me because
the book knows it should"*, *"the chill, not a quit, but a lean-back"*, *"not
because the book failed"*). A genuine near-miss is about **the reader's own
attention failing**, and it persists into the WHY: attention sliding, a thumb
slowing, a device turning into a treadmill, a retread, patience running out, a
conditional threat to quit. The second class is narrow and repetitive; the first
is not. That asymmetry is why the tool defaults to *resolved* and promotes only
on persistence markers — the errors then land in the small bucket a human can
actually read.

**Instrument:** `tools/almost_stopped_audit.py` (deterministic, free).
`--list standing` dumps the bucket to read; `--sample N` prints a fixed random
subset for hand-labelling.

**Measured.** 574 non-`none` entries across 1,616 gates. A hand-labelled random
sample of 20 came out **17 resolved / 3 standing (~85%)**; the tool reports 89%
corpus-wide, agrees with the hand labels **18/20**, catches **3 of 3** genuine
standing complaints, and its 2 false positives are both `dark-romance-control` —
the retired persona whose *design* was to hunt for the exit, so her vocabulary
is full of quit-threat language that then resolves. Her lane is excluded from
exit counts anyway (see rule above).

**The actionable set is small.** Dropping `dark-romance-control`: **459 quoted
moments across the live personas, 37 standing (92% resolved).** Thirty-seven
candidate near-misses for the entire book across six models — a list a human can
read in one sitting, which is the point of the split. `--list standing` prints
it.

**Caveat, stated plainly:** n=20, one labeller. Treat 85–89% as the order of
magnitude, not a constant, and re-measure before leaning on a precise figure.

### What changes

- **Never cite an `exits` count as "times this reader nearly stopped."** It is
  "times this reader named a moment." Roughly one in six is a genuine near-miss.
- **Before acting on an almost-stop, read its WHY.** If the WHY affirms the
  book, the entry is a *receipt that the chapter works under pressure* — the
  most useful thing the instrument produces, and the opposite of a defect.
- **The convergence test in rule 4 applies to the STANDING class only.** Five
  readers hovering at the same line and all resolving it is not convergent
  friction; it is five readers confirming the same beat lands. `peekaboo:99` is
  the worked case — 17 gates across 6 models quote it, and it is the chapter's
  strongest line, not its weakest.

## `queer-woman` deprecated as a tuning target (author ruling 2026-09-14)

**Not retired — deprecated as an objective.** Unlike `dark-romance-control` she
still runs: she stays out of `RETIRED_PERSONAS`, a run that names her does **not**
error, and her existing gates stand. What changes is what her output is *for*.

**The ruling.** The book was not designed for this reader, and tuning it to
delight her would break it for the ones it was designed for. Do not spend chapter
craft raising her column, and do not treat a low `queer-woman` score or an
unresolved `queer-woman` complaint as a defect on its own.

**What she is still for: sensitivity and representation, on request.** That is a
*correctness* function and it survives intact — above all the risk canon already
guards in `meta-note-taste-thread.md`, that Vee's queer arc, being engineered by
two people with a plan, reads as **desire installed in her rather than hers**.
Asking "is this portrayal defensible" is her job. Asking "is this portrayal
satisfying to her" is not. Run her when you want the former; ignore the latter.

**Split (author ruling 2026-11-29).** The sensitivity function now has its own
instrument, `queer-sensitivity`: a volume-mode read (no gates) through
`prompts/core-sensitivity-volume.md`, judging three things only — the queer
women's INNER LIFE (people, not devices), VILLAINY (harm tied to queerness), and
OWNERSHIP (the desire hers, judged across the volume) — with quoted NOTES on
both sides, then CONCERNS and a VERDICT. Run it with
`tools/capture_panel.py --volume --models <m> --personas queer-sensitivity`.
`queer-woman` returns to being a reader: her persona no longer ranks "someone
with a plan" as the trigger (it made her read the book's premise as the defect
from chapter one), and she now reads the women first, for inner lives. Still on
request, still not a tuning target. NOTES lines read `FOR | AGAINST · <criterion> — why` (2026-11-29); the first
sol read (`gpt-5.6-sol/queer-sensitivity--volume.md`, same day) predates that and
writes `<criterion> — for/against the portrayal, …`, so its tag column names the
criterion, not a verdict.

**Evidence behind the ruling.**
- Her column is the lowest in every row that has it — 7/8/8 against 9–10 on
  {{The Bench}}'s full 7×4 grid.
- Three lanes across **three vendors** converge on the same objection, and it is
  structural rather than local: the chapter is all Pace's eyes and the prose
  admires his tempo (`claude-opus-4-8` *"the book admiring his tempo for the third
  or fourth time"*; `glm-5.3` *"too pleased with its own slowness… the hand of an
  author savoring their own craftsmanship"*). That is a property of a
  one-aperture POV chapter. Trimming does not reach it.
- Worked case, {{Lesson}} ch026: held at CAPTURE 6 across a revision that moved
  `claude-opus-4-8` 6→8 and 7→9, charging *"hand me my suspicion, dissolve it in
  pleasure, prove the man immaculate, shame the woman for doubting."* Ruled a
  hostile read missing clues demonstrably legible to every other lane (see
  `meta/meta-triage-lesson.md`). A fix was drafted and **declined**.

**Consequence for scope.** The target matrix is **roster × 3** — `romance-graduate`,
`fsog-refugee`, `consent-sensitive`. A missing `queer-woman` lane is the intended
state, not a gap; do not propose catch-up runs to complete her column. Keep the
gates already on disk.

This does not touch the **cold-read** panel, a different instrument with its own
roster.

## Persona calibration and roster change (author ruling 2026-09-27)

**Why.** A 21-reader whole-volume run on a split experiment (31 chapters, branch
`split-vol1-experiment`) tallied "abrupt ending" and "the deception is owed" at
scale. Two frame defects were found first: `core-volume.md` told every reader the
volume was fifty chapters (fixed: live `<<N>>`, journals every tenth chapter, header
prints the span read), and the funnel's T3 asserts the reckoning it then asks about.
The author then questioned whether the impatience was the readers' or the prompting's,
and whether any roster reader came for the relationships rather than the heat.

**Design.** `tools/capture_calibrate.py`: chapters 12–18 single-go (one scene, three
retells, a Pace/Randi chapter, the fitting), jacket + the neutral `ensemble:core`
`ck-ch010` as memory (a stated deviation: not persona-owned, so the persona is the only
variable) + raw ch11, gates with the new HEAT/ROMANCE fields, a closing note to a
friend. Four subscription models × seven personas: revised `romance-graduate` and
`fsog-refugee` (history and habits, no numeric thresholds; the FSoG reader's dark-romance
exit added), `consent-sensitive` unchanged, two new drafts (`romantasy-refugee`,
`relationship-first`), and the two v1 texts as controls. 28 reads, all CONTINUE.
Report: `calibration/drafts-2026-09-27/REPORT.md` (removed 2026-10-25; in git history at `1903b4fb`).

**Findings.** Personas do not move scores (every persona within tenths per chapter; the
opus-4-8/sol lane offset of 1.06 exceeds any persona gap). Every persona treats the
retells as breathers (NEXT − CAPTURE +0.9 to +1.7 on 13/15/18, ~0 on scenes). The
complaint *mix* moves: the reckoning demand is a lens effect — `consent-sensitive` 17/32
items, FSoG 5→9 with the consent history, romance graduate 3 either way,
`relationship-first` 2. Removing the "third quiet chapter" rule made the romance
graduate name retells *more* (4→12), not less — the rule had not scripted the complaint.
`relationship-first` was the harshest and most distinct reader: 19/32 repetition/tic
items (mother's-voice beat, the shirt on the pillow, over-explaining), highest praise for
the talk texture, lowest demand for the reveal. `romantasy-refugee`'s scale risk never
fired (0 "too small") and her distinct value, series patience, cannot show in a window.

**Rulings.** (1) v2 texts replace v1 for `romance-graduate` and `fsog-refugee`; v1 kept in
`personas/archive/`. (2) `relationship-first` takes the third standing seat. (3)
`consent-sensitive` moves to on request: free-sample runs and any run touching the reveal
chapters; never weigh her T3 answers as demand. (4) `romantasy-refugee` is selectable for
the volume-close calibration only. (5) A persona trigger that fires on the book's design
(a retell lane, a POV's rose-colored view of a man) is hostility, not reading — personas
carry history and habits, never verdict templates. (6) Requests to resolve the deception
before the series end are out of scope by design: logged, never acted on.


## `line-editor` persona; `relationship-first` trimmed (author ruling 2026-09-28)

The first full run of `relationship-first` (188 gates, seven models, ch1–27, 2026-09-27)
read sharp: her gates annotate the prose — a feeling explained a beat after it was given,
the book narrating its own image, the same hour handed over a third time — and she quotes
her own persona text back ("the withholding is a shape"). Scores were ordinary (8–10, no
STOP); the sharpness was in the text. Three sentences of the persona drove it. The author
found that text catching things within and across chapters that prior full editing passes
had missed, and ruled:

1. **`line-editor`** — the 2026-09-27 `relationship-first` text, cloned whole
   (`personas/line-editor.md`; the same text is archived as
   `personas/archive/relationship-first-v1.md`). A craft instrument, not a tuning
   target: selectable, never in the default three. Read her gates as line-edit
   candidates, as the cold-read lane's complaints are read.
2. **`relationship-first`** loses the two line-editor sentences ("a sentence explaining
   the feeling the previous sentence already gave you"; "when a book has decided how you
   should feel about someone before you've decided yourself") and the phrase "that the
   withholding is a shape and not a stall". She keeps repetition-noticing and "what women
   talk about when the man isn't in the room". Applied forward from ch28; the 188 gates on
   disk were read under v1 and record its persona hash. Not re-read.

**Addendum (author ruling 2026-09-28, same day):** `relationship-first` also loses
"You notice what women talk about when the man isn't in the room." It was the
subject-keyed sentence left over from the v1 draft's "three women only talk about
one man", and it is the Bechdel shape whether or not it fires (5 of 188 gates
echoed it, none scored a scene down for being about Pace). The book is the
seduction of Vee; the brunches are designed seduction and are not to be steered
toward other subjects. The persona now says nothing about subject: texture
(paragraph one) and repetition are what she notices. `line-editor` keeps the
2026-09-27 text unchanged, sentence included.

## `line-editor` reframed: NOTES, whole-volume reads, quote verification, reader uptake (author rulings 2026-09-29/30)

**Why.** Two persona edits I made had taught the capture readers to track *scene shape*
(romance-graduate's 09-27 "a shape coming back … started to rely on it"; relationship-first's
09-28 "a scene you have already been given"), and the opus and fable lanes began spending
paragraphs on the book's designed staging — the brunches, the meals, the arrival-drink-bed
evening. That is the structure; it is not being changed. Both sentences were removed and the
83 tainted gates re-read (2026-09-29). The `line-editor` was then rebuilt so her catches are
*lines*, verifiable, and weighed against the readers the book is for.

1. **Persona.** `line-editor.md` loses "You notice what women talk about when the man isn't
   in the room" (it produced a Bechdel ledger on a one-woman chapter). She keeps the
   told-after-shown and editorializing detectors.
2. **Her own frames** (`capture_dag.PERSONA_FRAMES`, `capture_panel` volume mode):
   - `core-line.md` (per chapter): the critic prohibition is lifted to "a reader who notices
     the sentences"; a **NOTES** block sits between REACTION and the gate — up to eight
     lines, each an *exact quote of ≤25 words*, one tag from `repeat · told-after-shown ·
     explains · triad · filter · editorial · reach · other`, one clause of why. A *repeat*
     may point back to an earlier chapter, naming it and quoting the earlier line. **Scene
     shapes are not NOTES** ("a returning kind of scene is the book's business").
   - `core-line-mint.md`: her carry-forward gains a seventh heading, **WHAT I'VE MARKED**
     (quoted lines and gestures, with whose they were), so a flagged tell can live in
     summary memory. Ruling: the tell must live in summary memory to be caught.
   - `core-line-volume.md` (whole volume, one call): per chapter `CHAPTER n — title`, one
     READ sentence, up to five NOTES; then **ACROSS THE VOLUME** — phrases/gestures that
     return (every chapter, whose) and gestures that *belong to one person and turn up in
     another's hands*; then one VERDICT line. No gates: she is not a capture reader and her
     numbers never enter `capture_stats`.
3. **Quote verification is mandatory** — `tools/notes_verify.py --gate <gate>` /
   `--volume <record>`: every NOTES quote is a normalized substring of its chapter (italics,
   curly quotes and dashes stripped; an ellipsis splits the quote into fragments that must
   all appear); a miss walks back through earlier chapters; ACROSS THE VOLUME claims are
   checked per named chapter, using the parenthetical variant quoted for that chapter when
   she gives one. Misses are reported, never removed: the paraphrase rate is a finding about
   the instrument. (A false "misquote" call by the assistant on The Bench's mirror triad —
   the words were on the page, italicised — is what made this mechanical.)
4. **Reader uptake rule** (`--uptake`). For every flag tagged `explains`,
   `told-after-shown` or `editorial`, count the other readers' files (cold reads, capture
   gates, whole-volume records; never the line-editor's own) that quote a six-word run of
   the line, over the files that covered that chapter. **An interpretive sentence earns its
   place when it is the sentence readers quote.** Zero uptake with ≥6 readers on file
   surfaces the flag for the author; fewer than six reads as *unknown*, not zero. The
   author's finding behind this: top-selling romance is simpler prose with interpretation
   built in; pleasure readers read fast and keep the line that names what they felt. First
   run over Book A (fable-5-1, 2026-09-30): 34 of 39 interpretive flags were quoted by other
   readers (the most-quoted 53 of 162 files); five had no uptake.
5. **Diagnostics allowed.** `capture_dag.py --from N --to N` starts a lane at a chapter; the
   boundary checkpoint below it must exist. For a one-chapter diagnostic it may be
   **borrowed** from the same model's parent persona and must say so in its first line
   (`claude-fable-5-1/dag/line-editor/ck-ch010.md`, `ck-ch020.md`). Borrowed memory is
   never used for a capture reader's real run. (Exception: new-model trials, see "Borrowed history for
   new-model trials", 2026-12-12.)

**Findings from the first runs (fable-5-1, low effort).** Whole-volume Book A: 121/121
per-chapter quotes verified; ACROSS THE VOLUME 95/97 chapter attributions correct (two
wrong: perfume in Tannin, the lamp in Dear); the glass-turn tell found bleeding from Randi
to Vee inside Book A (What to Wear, Fed) where a regex sweep had found only the November
instances. Attention is flat by position (~200 words per chapter block; the dips are the
short chapters); the chapter-alone read of ch14 found two sentence-level items the
volume block did not, and the volume block stopped at exactly its five-note cap, so the
difference is the cap, not the middle. Chapter-alone ch30 (borrowed ck-ch020): the
"She cried" continuity catch — Vee does not cry in Broken In; Randi's account in Space
says she did (ruling pending). Whole-volume tokens: Book A ≈110k in, ≈9k out, one call;
per-chapter with raw-all memory would be 1.6M per lane for Book A and 5.9M for A+B, so
per-chapter reading keeps minting and whole-volume reading needs none below ~400k tokens.

## Gate renumbering: the filename is the only chapter key (repair 2026-10-05)

**The hazard.** A gate's chapter identity lives in its **filename** and nowhere else that
the tools read — `capture_dag.py` locates gates with `gate-ch{n:03d}.md` and
`capture_stats.py` parses the number out of `gp.name`. Reader-sequence numbers come from
the chronology, so **drafting a chapter into the middle of the chronology renumbers every
later chapter** and silently invalidates every gate filename above the insertion. Nothing
in the harness notices.

**What was found.** Inserting `{{Four}}` at reader-sequence 43 (2026-10-04) was expected to
shift gates ≥43 by one. A verification pass against each gate's own recorded chapter
title instead found **accumulated, un-propagated drift from earlier insertions**: bands of
+2 through +6 in `gpt-5.6-sol`, `gpt-5.5`, `claude-opus-4-8`, `glm-5.3` (gates ~57–70) and
`gemini-3.8-flash` (+4), with every `consent-sensitive` lane carrying bands at +2/+3/+4/+5/+6.
`claude-opus-5` and `claude-fable-5-1` were clean. Consequence: for the four older lanes,
every `capture_stats` aggregate above ch56 had been attributing reads to the wrong
chapters, and `--check-stale` had been comparing those gates' `prose-sha` to the wrong
chapter text. (Reads at ch31–56 were unaffected, so the 2026-10-04 ch31–56 cross-model
report stands.)

**How it was repaired — by recorded identity, never by arithmetic.** Each gate was renamed
to where its *own content* says it belongs, in this order of keys: the `GATE n — Title`
line matched to the chronology; a normalized/slug fallback (models sometimes write
`broken-in` or a truncated title); the header's `· gate chNNN ·`; `prose-sha` matched
against `chapter_sha(n)`; and for one file, identifying detail in the reaction text.
698 files moved across 29 lanes; 820 were already correct; nothing was left unplaced.

**Two residues to know about.**

- **The internal `GATE n — Title` line was deliberately not edited** — it is the model's
  own output and part of the record. In a renumbered gate it reports the number that was
  current when the read happened, so it will disagree with the filename. **The filename is
  authoritative; the title on that line is the reliable field.** Six gates also carry a
  model-mistyped title (e.g. `GATE 26 — Sorority` on a read of {{Gone}}); they are in the
  correct slot.
- **Decade checkpoints were not re-minted** (author ruling: no mints). In the previously
  drifted lanes, `ck-ch050` and above consolidate a span that no longer matches their
  name, and **none of them contains {{Four}}**. Gates at 43–50 are clean (boundary 40, and
  the raw window covers 43); anything built above 50 on those checkpoints carries a hole
  where {{Four}} is. Those lanes cannot be extended past 50 without re-minting.

**Standing rule.** After drafting a chapter into any position but the end, re-run the
repair before trusting `capture_stats` or the staleness tiers.

### The repair is a committed tool now (2026-10-07)

`tools/renumber_gates.py`. Three modes:

- `--verify` — no edit argument, mutates nothing: checks every gate's recorded identity
  against its filename. **Run this after any structural edit to the chronology.** Exits 0
  when the tree is consistent.
- `--removed N --check` / `--inserted N --check` — builds the complete plan and **proves its
  invariants before touching a single file**: no two sources claim one destination, and no
  destination is occupied by a file the plan does not move. Mutates nothing.
- `--apply` — executes, two-phase (every source to a temp name, then into place), so no
  rename can collide mid-run.

**Position moves, identity verifies** — the inverse of the 2026-10-05 pass, and correct only
*because* that pass normalised the filenames. The baseline is trusted and one structural edit
has happened since; if identity and position ever disagree the run halts and changes nothing.
Hand-rolling this is how two partial mutations happened on 2026-10-07 before the tool existed:
one gate at the removed position had no `GATE n — Title` line, was skipped, and silently
blocked a destination. The plan validator reports that case for free.

`KNOWN_MISTYPES` in the tool allowlists the documented model-typo gates so `--verify` can
exit clean.

### Experiential-order restructure: three chapters into two (2026-11-04)

{{Above Him}} / {{Not in Your Bed}} / *In His Hands* (old 32/33/34) became {{Not in Your Bed}}
(32: the old Above Him Fri–Sat movements + the old School Nights) and {{Above Him}} (33: the
old In His Hands + the drawer morning); *In His Hands* retired. Not a `--merged` case (both
surviving positions hold new prose), so: `--removed 34 --removed-policy retire
--retire-name read-retired-in-his-hands-ch034.md` per tree, then the gates still at 32 and
33 — reads of prose that no longer exists at that position — were renamed by hand to
`read-restructured-<old-slug>-ch0NN.md`. Positions 32–33 are gaps until re-read.
`--tree dag-v3` was added the same day: the tool had globbed only the chain-era `dag/`
tree, so it would have skipped the memory-v3 lanes.

### Accumulated drift repaired by identity (2026-11-20)

After {{Remembrance}} (ch16) was drafted in, `--verify` found 457 mismatches across the `dag`
tree in bands of +1 to +5 and −4: several structural edits ({{Nachtmusik}}, {{The Induction}}
moving after {{Rock}}, the {{Burn}}/{{Postcard}} order, {{Remembrance}}) had never been
propagated, so no single `--inserted` step could repair it. Repaired the 2026-10-05 way, by
recorded identity: each gate moved to the position its own `GATE n — Title` line names,
planned and validated with the tool's own `validate()` and applied with its two-phase
`apply_plan()` (464 moves, headers rewritten, 0 collisions). The seven `GATE 32 — School
Nights` reads are reads of {{Not in Your Bed}} under its former title and now sit at ch034;
`--verify` counts them as "no title line" because the old title is not in the chronology.
Result: 618 gates, 611 identity matches, 7 position-trusted, 0 mismatches.

### Reviewed diptych renumbering (2026-10-23)

`renumber_gates.py --merged FIRST SECOND` handles an adjacent pair whose merged
chapter has already been reread at FIRST. Supply the reread's recorded
`--preserve-prose-sha` (repeatable): a matching title and hash preserve that gate
byte-for-byte. Both superseded standalone reads are retired under unique
`read-merged-<slug>-chNNN.md` names, outside the gate namespace. A lane that has
not read the merge keeps a gap rather than inheriting a standalone review as a
review of the whole diptych. Later gates move down one; only their harness
header changes, never the reader's reaction or internal GATE line. Retirement
and temporary-file collisions fail the check before any mutation.

`--keep-aligned` is an explicit option for mixed trees: later gates whose title
already matches their current position stay put. All destinations still pass
the same collision check. Do not use this to waive an identity mismatch.

Author authorized the Fed reconciliation on 2026-10-23 after reviewing the
merge: 945 gates moved, 21 standalone reads retired intact, 15 merged-Fed gates
preserved intact, and 16 already-aligned tail gates left in place. The command
used `--merged 21 22 --preserve-prose-sha 332b2e10547e --keep-aligned`, first
with `--check`, then `--apply`. `--verify` reports 1,339 gates and zero
mismatches (46 legacy gates have no title line and remain position-based).
Exact destination bytes were compared with the pre-rename backup. No cold-read
files or checkpoints changed. Checkpoints retain their historical reading
spans; this repair does not remint memory. Supersedes the temporary hold on
renumbering while the author assessed the merged chapter.

### GPT-5.5 retirement (author, 2026-10-23)

GPT-5.5 is retired from both active rosters because the Codex subscription
account rejects it. Unlike the earlier erasures, its historical reviews,
gates and checkpoints are retained: the ensemble configuration and past
manifests still reference its checkpoint lineage. Default `capture_stats`
includes only active-roster models; `--model gpt-5.5` explicitly inspects
history. The retirement does not silently substitute another donor into
`ensemble:core`; that blocked dependency needs a separate source decision.

### Chapter numbers in this document are as-of-run (2026-10-07)

Every chapter number in the results history above is the reader-sequence position **at the
time that run happened**, and the sequence has shifted twice since: **+1 at position 43**
(drafting {{Four}}, 2026-10-05) and **−1 at position 54** (merging {{Not Enough}} into
{{The Usual}}, 2026-10-07). Do not renumber historical findings — they are facts about a
report. Resolve an old number through the chapter **title** the entry names.

**Corollary for any doc citing a gate:** cite by **reader + chapter title**, never by
`gate-chNNN.md:LINE`. The number moves on every structural edit and `--fresh` overwrites a
gate in place, so number+line citations rot twice over. Three such citations in
`meta-note-vol2-consequences.md` had rotted by two renumberings before anyone noticed;
repaired 2026-10-07.

### Correction: the provenance header is OURS (2026-10-07)

The rule above — "the internal `GATE n — Title` line was deliberately not edited" — is right,
and it conflated two different things. **The model's `GATE n — Title` line is its own output
and is never touched.** The italic `*capture-dag-v2-rich · gate chNNN · …*` header is **harness
metadata we write**, and there is no reason for it to lie. `renumber_gates.py --apply` rewrites
`· gate chNNN ·` on every move, so filename and header always agree and a future repair has an
unambiguous key. That conflation is what made identity ambiguous and produced the four
spurious outliers chased on 2026-10-07.

### Merges create orphan gates; insertions never did (2026-10-07)

Folding {{Not Enough}} into {{The Usual}} as panel two removed reader position 54. Sixteen
gates were reads of a chapter that no longer exists independently — a case no insertion
produces. `--removed-policy` makes it explicit: `retire` renames them out of the `gate-ch*`
namespace (parsed by nothing, still readable), `delete` removes them. **Author ruling
2026-10-07: deleted.** git holds them at `ab888b30`.

### Persona lanes erased (author ruling 2026-10-07)

`consent-sensitive` (357 gates), `relationship-first` (208) and `line-editor` (3) were erased
rather than renumbered. Every `consent-sensitive` gate dated 2026-09-12 to 09-27 — all of it
predating {{Four}}'s insertion at position 43 — so no lane had ever read {{Four}}, the whole
sequence was pre-{{Four}} numbering, and the checkpoints carried a hole where it sits; they
could not have been extended without re-minting regardless. `relationship-first` and
`line-editor` are not in the persona table at all. The assembled `consent-sensitive--volume-dag*`
summaries were **kept**, matching the `dark-romance-control` precedent: the readable record of
a retired persona outlives its gates and participates in no numbering. The panel is now
8 models x 2 personas, 946 gates.

## Default panel drops to two readers (author ruling 2026-10-10)

The default capture panel is **`romance-graduate` and `fsog-refugee`** — the two
primary-vector readers. The target matrix is **roster × 2**, superseding the
roster × 3 of 2026-09-14 and its 2026-09-27 revision.

`relationship-first` gives up the third seat and joins `consent-sensitive`,
`line-editor` and `romantasy-refugee` as **selectable, on request**. Its gates stay
on disk as history; do not extend them without a specific request, and a lane
missing from its column is the intended state, not a gap — the same rule that
already governs `queer-woman`.

Enforced in `capture_dag.py`: `PERSONAS` is the two, and `relationship-first` moved
into the selectable half of `ALL_PERSONAS`, so naming it still runs and a bare run
never opens it.

## `claude-opus-5-5` ch004–ch040 gates are not part of its chain (2026-10-10)

The lane's carry-forward at the ch040 boundary is a **bootstrap**: `ck-ch040` is a
verbatim copy of `claude-fable-5-1`'s, taken 2026-10-05 by author ruling, and the
file says so in its own header. Reading ch041+ with fable's memory **is** the point
of the lane.

On 2026-10-10 a `--to 43 --fresh` run on this lane also generated **gates ch004
through ch040 and `ck-ch010/020/030`, for both personas** — 74 gates and 6
checkpoints. They are genuine `claude-opus-5-5` readings and they are committed as
such, but they are **not** the lane's memory chain and must not be read as one:

- `ck-ch040` was not re-minted (`--fresh` is scoped to the target chapter), so it
  remains fable's copy. The new `ck-ch010/020/030` therefore feed nothing.
- The ch043 gate — before and after that run — was read through the bootstrapped
  `ck-ch040` plus raw ch041..ch042, not through these gates.
- So this lane is **not an independent memory lane**. Weight its continuity
  assertions as correlated with `claude-fable-5-1` from ch040 on; its reaction to
  the chapter in front of it is still its own.

**Why they exist, and the survey rule that follows.** The pre-run survey checked
each lane's *last* gate and whether the target gate existed. Both passed —
`last=gate-ch054`, `has43=yes` — while ch004..ch040 were missing, so a lane
reported as a one-call re-read spent ~37 reads and 3 mints. **Counting endpoints is
not a survey.** Count the *missing gates across the whole 1..N range* plus a mint at
every decade boundary <= N, and report that number before spending — the existing
rule in Step 2, which this run did not follow. A lane can have a hole in the middle.

## Stale ck-ch060/ck-ch070 rebuilt on four lanes (2026-10-11)

`claude-opus-4-8`, `gemini-3.8-flash`, `gpt-5.6-sol` and `gpt-5.5` (both personas)
carried ck-ch060/ck-ch070 minted 2026-09-11..19, when the reading order put
Boyfriend and Coming Due earlier. Their ch71/72 re-reads met those chapters as
repeats ("an exact verbatim replay of Chapter 68"); gemini scored ch71 4 and 5. The
four lanes were re-read ch56–72 in current order with `--from N --to N --fresh`,
re-minting both checkpoints; gemini's ch71 went to 10/10 on clean memory. Their gates
past ch72 (to ch75; gemini to ch78) are still old-order. **Survey rule addition:** a
gate's `GATE N — Title` must match the current sequence, not just exist — a reorder
leaves a full, wrong lane.

## queer-woman ch054 from a borrowed seed (author request 2026-10-11)

One sensitivity read of My Friend Randi per model (the eight capture models). No
queer-woman lane existed, so each `queer-woman/ck-ch050.md` is that model's
**romance-graduate** ck-ch050, copied with its header replaced by a neutral
`borrowed seed` line (the header is fed to the reader verbatim). Read with
`--from 54 --to 54`. These lanes are not a queer-woman chain: gates 1–53 do not
exist and the memory is another persona's.

Same technique for **ch070 On Her Floor** (2026-10-11): each `queer-woman/ck-ch060.md` is
that model's romance-graduate ck-ch060 under a `borrowed seed` header; read with
`--from 70 --to 70`. The decade mint that follows a ch070 gate failed on every lane
(it needs gates 61–69, which these lanes don't have), so no queer-woman ck-ch070
exists — the intended outcome.
Same technique for **ch071 Boyfriend** (2026-10-11): borrowed romance-graduate ck-ch070 per model, `--from 71 --to 71`; one read each, no mint.

## gpt-6-astra excluded from evidence (author ruling 2026-10-11)

Do not run or weigh `gpt-6-astra` gates. It is a super-complainer: on `low` effort it
behaves like other models at high or max reasoning, so its complaints are not
comparable with the panel's. Its existing gates stay on disk as history.

## ALMOST-STOPPED at a 9 or 10 (author reminder 2026-10-11)

An ALMOST-STOPPED attached to a CAPTURE of 9 or 10 often marks the chapter's most
impactful sentence rather than a defect: the reader names the line that hit hardest.
Read the quote and the reason before treating it as a complaint.

## Read-to-read variance (measured 2026-10-11)

Panels vary in size, so state score movement **per lane**: points moved divided by
lanes read (e.g. 5/16), never as absolute points.

Measured on identical prose: `the-pointing-game` ch3 with option A applied, read twice,
`--to 3 --fresh`, 8 models x romance-graduate and fsog-refugee (N = 16), no checkpoint.

| Read | CAPTURE mean | NEXT mean |
|---|---|---|
| A, first read | 8.75 (140/16) | 9.25 (148/16) |
| A, second read | 9.06 (145/16) | 9.50 (152/16) |

Swing: 5/16 = 0.31 CAPTURE per lane. Five lanes moved, all by 1 and all upward:
opus-4-8 fsog 7→8, opus-5 rg 8→9, sol rg 9→10, sol fsog 9→10, gemini fsog 9→10. The
other eleven held exactly. The author predicted the rebound (4–7 of 16) before the
second read. The author reads this swing as probably an outlier; **keep collecting
same-text repeat reads and A/B pairs in the log below** until the noise band is
measured rather than guessed.

How to use it, provisionally:
- A difference of about 0.3 CAPTURE per lane is within run-to-run noise.
- So is direction-consistency. The first read had five lanes down and none up
  against the baseline, and it reversed.
- One lane moves by 1, occasionally 2, between reads of the same text.
- Before attributing an A/B difference to an edit, read the moving lanes' WHY and
  ALMOST-STOPPED for whether they name the edited lines. If they don't, or the
  difference is within the band, re-read the same text before ruling.

### A/B and repeat-read log

| Date | Chapter | Variant | N | CAPTURE mean | NEXT mean | Note |
|---|---|---|---|---|---|---|
| 2026-10-11 | ch1 the-bench | face paragraph cut | 16 | 9.19 | 9.13 | |
| 2026-10-11 | ch1 the-bench | restored | 16 | 9.31 | 9.19 | 3 mirror-section ALMOST-STOPPEDs |
| 2026-10-11 | ch1 the-bench | restored, :509 trimmed (A) | 16 | 9.13 | 9.19 | kept |
| 2026-10-11 | ch3 the-pointing-game | frame payoff cut | 16 | 9.13 | 9.44 | |
| 2026-10-11 | ch3 the-pointing-game | frame restored (A), read 1 | 16 | 8.75 | 9.25 | |
| 2026-10-11 | ch3 the-pointing-game | frame restored (A), read 2 | 16 | 9.06 | 9.50 | same text as read 1; kept |
| 2026-10-12 | ch3 the-pointing-game | :49 full (four statements of the move) | 16 | 8.94 | 9.38 | 2 complaints on the caption, 0 ALMOST-STOPPED |
| 2026-10-12 | ch3 the-pointing-game | :49 one statement (version a) | 16 | 8.94 | 9.38 | 1 ALMOST-STOPPED on it; 14/16 restate the move in their own words (full version: 13/16) |
| 2026-10-12 | ch55 nothing-underneath | door-line + "Vee, I—" (standing gates, mixed read dates) | 16 | 9.25 | 8.88 | baseline; 4 readers quote the door-line feeling December come back |
| 2026-10-12 | ch55 nothing-underneath | no door-line; "Vee, I l—", Vee reads the wall | 16 | 9.25 | 8.88 | 16/16 quote "l—"; 15/16 hear *love*, fable rg holds it open; 3 ALMOST-STOPPED on it (at 8, 9, 10) |

### Lane-scoped renumbering and the Long Way merge (2026-10-25)

`renumber_gates.py --lanes MODEL/PERSONA ...` restricts a plan (and `--verify`) to the
named lanes. It exists because the lanes are not all at one baseline: the
{{How It's Done}} merge of 2026-10-23 (Turned Up folded in) was never propagated to the
`fsog-refugee` and `queer-woman` lanes or to `claude-fable-5-1/romance-graduate`, which
`--verify` reports as +1 from ch018 (438 mismatches at 5c61a4ed). Repaired the same day
(see below).

The Long Way was merged into {{Substitution}} on 2026-10-25 after a capture test
(`split-experiments/merge-substitution/` (removed 2026-10-25; in git history at `1903b4fb`)). On the seven aligned romance-graduate lanes
(claude-opus-4-8, claude-opus-5, claude-opus-5-5, gemini-3.8-flash, gemini-4-argon,
glm-5.3, gpt-5.6-sol), each standalone Substitution read was retired by hand to
`read-merged-substitution-ch005.md`, the test's merged read was placed at `gate-ch005.md`,
and `--merged 5 6 --preserve-prose-sha 18336f94a8c1 --lanes …` moved 483 gates and retired
7 Long Way reads; `--verify` on those lanes reports zero mismatches. Checkpoints were not
reminted, so `ck-ch010` and above consolidate a span one chapter longer than their name.

**Drift repair (2026-10-25).** The 16 drifted lanes were brought forward in two steps,
each against the chronology it belongs to. (1) With the 5c61a4ed chronology restored
in the working tree: `--merged 17 18 --preserve-prose-sha 0738735086d3 --keep-aligned`
(446 moved, 16 Turned Up / standalone How It's Done reads retired; the one merged read,
gemini-4-argon/fsog-refugee, preserved). (2) With the current chronology: each standalone
Substitution read retired by hand, then `--merged 5 6` (556 moved, 9 Long Way reads
retired). `--verify` over all lanes: 1,110 gates, 0 mismatches.
Two casualties of the drift were found and handled. The 2026-10-24 fresh {{Gone}} reads
had been written into `gate-ch023`, which in the drifted lanes held each lane's
{{Sorority}} read; those eight Sorority reads were restored from `c8fc38af^` to their
correct slot, and the older, now duplicate Gone reads were retired as
`read-superseded-gone-chNNN.md`. Gates whose `GATE n — Title` line is bold
(`**GATE …**`) had been counted as untitled and moved by position alone; `TITLE_RE`
now accepts the bold form (untitled, position-trusted gates across all lanes: 55 at 5c61a4ed, 8 now).

## Checkpoint staleness after a plot addition (author ruling 2026-11-01)

The staleness tiers treat `checkpoint` as "almost never" actionable, because a style edit
leaves a consolidated summary true. **An edit that adds a plot event later chapters refer
back to is the exception.** The old mint does not contain the event, so any downstream
re-read that names it reads against memory that never saw it. Before re-reading, delete the
stale `ck-ch<B>` through the target's boundary in each affected lane and let the harness
re-mint. Worked case: Four's morning panel (ch36, added 2026-10-31). Argon fsog-refugee's
Oct 28 `ck-ch040` lacked it, and its ch45 re-read of The Usual said *"WHAT?! We haven't even
seen that morning yet!"* That gate was discarded and re-read after re-minting `ck-ch040` and
`ck-ch050`.

## Memory v3: no summary of a summary (author ruling 2026-11-01; ADOPTED 2026-11-02)

**The defect.** The chain mint (`ck-ch<B>` = previous `ck-ch<B−10>` + the decade's raw prose +
her gates, in her voice) is the retired cold-read chain at decade granularity: by ch70, seven
re-summaries deep. Measured on opus romance-graduate, `ck-ch050` holds ~170k words of novel in
2,192 words, and the bench night, chapter 1, has decayed to *"Where the bench/table sits in
his bedroom. Still haven't seen it again."* The grounded cold-read `ck-ch040` (one hop from
raw prose) still has the whole night and a per-chapter POV index. Readers treated the
recollections as news — glm romance-graduate at ch45: *"there's a bench scene in his history
with Randi I never saw."* The cold-read SPEC already ruled the cause: the decay is the chain
itself, not a missing instruction.

**Option 1 (adopted for trial).** `tools/capture_dag.py --memory grounded`, gates in
`<model>/dag-v3/<persona>/` (outside the `*/dag/*` glob of `capture_stats`/`capture_delta`):

- **Facts:** the cold-read lane's grounded checkpoint at the decade boundary, shared by every
  capture lane (`ensemble-config.toml [capture].fact_checkpoint`), plus the raw window.
  The capture harness never mints facts.
- **Persona, never re-summarised:** WHAT I SAID — every reaction verbatim for the current
  volume, the gate blocks verbatim for earlier volumes; and MY LEDGER — fears, loves, grudges,
  suspicions, waiting-fors. Each gate ends with a `LEDGER` block of deltas (`+ KIND: …`,
  `~ <id> <STATUS>: …`); code folds them. Ids are `<kind letter><born chapter>.<k>`, so a
  re-read never renumbers another chapter's entries. Settled entries stay visible: a reader
  remembers a grudge she let go of.
- **No capture mints at all.** Frame: `prompts/core-chapter-v3.md`.
- `--borrow-history` (diagnostic): missing v3 gates are taken from the chain lane, and the
  ledger is seeded by one call over those verbatim reactions (`prompts/core-ledger-seed.md`,
  `ledger-seed-ch<K>.md`), the one permitted hop.

`--memory full` is the same persona memory with the raw book (ch1..N−1) in place of the
checkpoint and window: for final pre-pub reads only (~380k tokens at ch72).

**Cost.** Measured prompts (characters ÷ 4): ch45 opus 34k → 55k, sonnet → 45k. At the end of
Volume Two (ch47) the verbatim-everything variant measured 75–109k against 32–37k; option 1
sits between, because earlier volumes contribute only their gate blocks.

**A new era.** The prompt sha changes, so v3 gates are never compared to chain gates by
`capture_delta`. Adoption needs a baseline v3 read and fresh test-retest pairs.

**Stored alternatives, to reconsider if option 1 disappoints:**
- *All reactions verbatim, every volume:* the purest; ~2.5–3× chain input by ch47 (fable most).
- *Ledger plus gate blocks only, no full reactions:* ~1.5×; keeps the fears and grudges, loses
  her texture.
- *Cap reaction length in the persona frame:* cheapest; changes the instrument itself.
- *A persona summary at each volume seam:* the one summary hop the author allowed; not needed
  while the gate blocks and ledger carry earlier volumes.

**Fact staleness.** v3 reads a checkpoint the capture harness does not own, so the gate
staleness report cannot see it. The harness recomputes the checkpoint's recorded
`bundle-sha256` against current prose (ch1..B) and warns `STALE FACTS` before the run and in
the gate header. Found by the trial: the shared `ck-ch040` (minted 2026-10-30) predated Four's
morning panel (2026-10-31), and glm's v3 ch45 read called the green panties "the green
nightgown". Same rule as above: after a plot addition, re-mint before re-reading.

**Facts only, audited (author ruling 2026-11-01).** The checkpoint is someone else's memory;
its Impression, Symbolism, Open questions and relationship axes are the extractor's readings,
and the fact sections leak readings too (opus ch022/030/040 carried "the reader sees the whole
thing was steered", "'Not yet' implies…", "The reader suspects Randi looked in it"). So v3
feeds only the fact sections (Who's who, Relationships without axis lines, What I know that
they don't, Motifs & images, Story so far), and only the sentences an evidence audit
established. `tools/checkpoint_audit.py` labels each sentence against raw prose ch1..B — FACT
with a verbatim quote, INFERENCE, UNSUPPORTED, CONTRADICTED — and code verifies every quote
(a FACT whose quote is not on the page becomes UNSUPPORTED). A mixed sentence may be TRIMmed to its fact part, but
code accepts a trim only if the kept text is a contiguous run of the original: the auditor
can delete, never write. Bold structural labels are kept as structure, not audited.
Decisions are keyed to each claim's text, never its position, and the auditor's raw output
is stored, so `--reparse` re-scores after a code change without a model call. It writes
`audit-ck-ch<B>.json` beside the checkpoint, keyed to its sha256. First results (opus
auditing opus): ck-ch030 29 sentences dropped / 23 trimmed of 509; ck-ch040 37 / 15 of 618,
including every reading planted in the fact sections. **No one acks anything**
(author: mints are infrequent and should not need the author): the audit runs at the end of
every `checkpoint_extract.py` mint and on first use by `capture_dag.py`, and the projection
applies it deterministically. If an audit fails, the read proceeds on the unaudited fact
sections and the gate header says so. Auditor: `[capture].fact_auditor`. The cold-read
lane's reads are unchanged.

**Risk to watch.** A model fed its own words tends to escalate a grudge and quote itself. The
ledger makes FORGIVEN / DISPROVED / FADED first-class, and the frame says she may have changed
her mind. The trial compares complaint inflation against the chain gates for the same chapter.

## Consensus fact memory: slots, no lineage, 2 agreeing (author rulings 2026-11-01)

`tools/fact_consensus.py --to B` → `reviews/cold-read/fact-consensus/ck-ch<B>.md`; capture v3
reads it when `[capture].fact_checkpoint = "consensus"`. Replaces one model's checkpoint as
the fact source without inheriting `core`'s brittleness (exact model ids pinned in manifests;
per-model seed lineage, so a swap meant minting a model's whole history).

- **Slots, not models** (`[facts.slots]`): anthropic, openai, google, and **diversity** — the
  less stable families (deepseek and kimi were solid, then flaky for a month), a fallback chain
  tried in order: glm-5.3, muse-spark-1.3, then muse-wonder ($4/$20) only if both fail. Each
  artifact records who filled each slot and is judged current by its prose hash alone; a slot
  change affects only the next mint.
- **No lineage:** every slot reads raw ch1..B every time (all families have 1M windows).
- **Claims:** `SECTION | ch<n> | fact | "quote"`, one fact per line; every quote verified on
  the page by code. POV is its own section, settled by code majority (a POV folded into a
  compound claim was lost at ch8–10 in the first test).
- **Agreement:** a matcher only groups; code admits a group with members from ≥ 2 slots and
  uses the shortest member's own words. A failed slot degrades, never fails, the build.
- **Then the evidence audit** (two models can share a reading).
- `--force` rebuilds from cached slot extractions; `--reextract` calls the slots again.

Test, ch1–10 (2026-11-01): 3 slots admitted 185 facts (76 unanimous); adding diversity (glm)
admitted 231 (47 four-way, 80 three-way, 104 two-way), 1,894 words; POV consensus on all ten
chapters; audit 248 FACT / 1 INFERENCE / 1 TRIM / 1 UNSUPPORTED of 251 sentences. Paid:
argon $0.38 over two runs, glm $0.04. The auditor once escaped quote marks inside its quotes
(`\"Red,\" she said`) and 19 true facts failed verification until the matcher stripped
escapes. **Knowledge-gap rule B (author ruling 2026-11-01).** The page shows an event without a
character present; "X does not know" is a deduction, so the audit labels it INFERENCE, yet it
is the dramatic irony the reader carries ("Vee does not know that Pace and Randi planned his
approach", written independently by sol, argon and glm). In a consensus artifact a KNOW claim
the audit calls INFERENCE is kept when (1) ≥ 2 slots wrote it, (2) its quote is on the page,
and (3) it is in plain knowledge form — "X (and Y) does not know / knows / knew / was not told
/ thinks / believes / assumes", checked by code (`checkpoint_audit.KNOWLEDGE_FORM`). The form
check keeps readings out: "Randi will never know", "Retellings drift", "The reader suspects…"
do not match. UNSUPPORTED and CONTRADICTED are never kept. Single-model checkpoints stay
strict (no slot support exists there).

**Through Volume One, and four fixes (2026-11-01).** ck-ch010/020/022 built. Fixes after the
first ch22 build lost "Trade" (three slots wrote it): quotes verify on words, not punctuation;
a compound claim may back several groups; matching runs chapter by chapter (opus, free);
a slot that ignores the format (glm at ch20: 2 of 239 lines verified) fails and falls back;
slot caches are per model. Admitted at ch22 rose 378 → ~550; against opus's single ck-ch022
only the deadbolt went missing among 25 marker terms. **Detail quotes (author ruling):** the
shortest member's wording flattened Randi's ch1 bottle cap to "a sharp edge under her
thumbnail"; MOTIF, WHO and REL facts now carry the most detailed member's verified quote on a
`  > "…"` line beneath them (the page, never a reading; the audit treats it as structure and
drops it with its fact). STORY stays bare. ck-ch022 projection: 6,351 words.

**Adopted (author ruling 2026-11-02).** After trials at ch21, ch36, ch45 and ch56 (opus,
sonnet, glm, argon; opus-only and consensus facts) held scores within noise and carried the
cross-chapter facts the chain lost (the ch56 arrival tied to ch36's morning by every v3
gate, where a chain gate asked "is this the first time since the green panties?").
`[capture].memory = "grounded"` is the single era switch read by capture_dag (default
memory), capture_stats and capture_delta (lane directory `dag-v3`). The chain lanes stay in
`dag/` as history. Before capture_delta can judge a v3 re-read it needs a v3 baseline read
and test-retest pairs; until then it reports no verdict.


## Roster: opus on demand (author ruling 2026-11-03)

`claude-opus-5-5` moves from the default `[capture]` roster to `available`; `claude-sonnet-5-5`
is the routine Anthropic lane. Their v3 romance-graduate CAPTURE correlates r 0.71 (47 ch),
close to opus's own chain-vs-v3 test-retest (0.82); Heat r 0.88. Run opus on chapters you
have rewritten. Anthropic end-of-gate friction and ALMOST-STOPPED entries are lane style
(opus named an exit in 47/47 fall chapters): count one only when it concentrates across
independent reads or another family corroborates it (`tools/friction_check.py`).


## Chain era removed; v3 lanes move to `dag/` (author ruling 2026-11-14)

The chain-era gate trees (`<model>/dag/`, retired as a memory era 2026-11-02) were deleted
from the working tree at `3b27cd07`, and every v3 lane moved from `<model>/dag-v3/` to
`<model>/dag/` in the commit after it; `dag-v3-full/` becomes `dag-full/`. The chain gates
were weeks stale and kept surfacing as current reader feedback. They remain in git: read
one as `git show f1c719a5:reviews/capture-panel/<model>/dag/<persona>/gate-chNNN.md`.
Chain-era citations in `meta/` were rewritten to that `f1c719a5:<path>` form, so no old
path now resolves to a v3 file. `capture_dag` refuses `--memory chain` and
`--borrow-history`. Gate headers still name their protocol (`capture-dag-v3-grounded`,
`capture-dag-v2-rich`), which is now the only in-file marker of era. Earlier sections of
this SPEC that say `dag-v3/` mean today's `dag/`; those that say `dag/` mean the chain era.
`split-experiments/` was removed from the tree the next day (2026-11-15; in git at `b5081613`).
The trials this SPEC cites by name (`v3-ch21`, `v3c-ch45`, `date-fix`, …) are read from there.
`capture_dag --experiment NAME` still writes a fresh trial under `split-experiments/NAME/`.

## Default lanes, 2026-12-22 (author ruling): explicit pairs, chosen by actionable yield

`[capture].default_lanes` now lists the default (model, persona) pairs explicitly; when it is
set, a bare run reads exactly those, and `--models`/`--personas` narrow by filtering them. The
rest of the 2026-11-21 rule below (narrow-only, `--lane` for anything else, `--paid-ok`) stands.

**Why these lanes.** A read of the reaction **bodies** (not the ALMOST-STOPPED lines, which are
mostly quoted high points) on the same 12 chapters (31, 36, 38, 41, 45, 48, 51, 54, 60, 65, 70,
76) in every lane, classifying each finding as craft, trust, appetite, hook or noise and
checking quotes against the scene (2026-12-22):
- **Actionable per 10 chapters:** sonnet 13–18 (free), helium 11.7, sol 4–5 (free), ergo-fsog
  3.3, deepseek 1–2.5, argon 5.0 (mostly duplicates of helium and sonnet), glm 1.3, flash 0.
- **Diversity:** CAPTURE scores track the chapter for every lane (r .71–.89), so scores add
  little independent signal; the three Gemini lanes overlap (score r .64–.79; three of argon's
  four craft finds were helium's). One Gemini lane is enough.
- **Persona:** within a model, sol reads nearly the same as bicurious or sapphic; sonnet's two
  personas each find about half their issues alone, bicurious skewing to pacing and
  repetition. Consistent with the 2026-12-20 jacket-panel finding (persona outweighs model;
  bicurious ≈ straight; sapphic its own cluster). So bicurious runs on the free lanes plus
  near-free deepseek; sapphic carries the paid Gemini lane (helium).
- **Moved to on demand:** glm-5.3, gemini-3.8-flash, gemini-4-argon. Paid spend falls from about
  $0.80 to about $0.27 a chapter.
- Confidence low to moderate (8–12 chapters per lane; persona tangled with model for helium).

**Note on helium's thinking level.** On the direct Google route `--effort` is ignored; the
thinking level is `--google-thinking` (default: the model's own default). The helium reads the
author judged most useful ran at that default.

## Default lanes: romance-graduate only; every other lane named (author ruling 2026-11-21)

Supersedes the 2026-10-10 "roster × 2". A **lane** is one (model, persona) pair. The default
lanes are every `[capture].models` reader as `[capture].default_persona` (`romance-graduate`);
`claude-fable-5-1` moved to `available` the same day (it held no `dag/` gates). In
`capture_dag.py`, a bare run reads exactly the defaults; `--models`/`--personas` only narrow
them and refuse any combination outside them; every other lane (an on-demand model,
`fsog-refugee`, `queer-woman`, any on-request persona) is named in full with
`--lane MODEL:PERSONA`, and `--lane` alone runs only the named lanes (`--with-defaults` adds
the defaults). Any OpenRouter lane needs `--paid-ok`. Cause: a re-read of ch016–ch017 copied
every lane holding a gate for the chapter, adding opus, carbon, hydrogen, kimi and sol
`queer-woman`, none of them named by the author. The cold-read harness got the same treatment:
`cold_read_grounded.py` needs `--on-demand` for a `[panel].available` reader,
`--allow-retired` for a retired one, refuses unknown ids, and needs `--paid-ok` for any paid lane.

## One reader text across instruments (author ruling 2026-11-21)

Every blind instrument reads the chapter as the book ships it:
`checkpoint_bundle.reader_chapter_text` (clean prose plus the reader-facing date lines).
`capture_dag.chapter_block` uses it for the real lanes (byte-identical to the earlier
`DATED` path; `--undated` experiments still read bare prose); `cold_read_grounded.py` uses
it for the raw window and the chapter; `structural_edit.py` builds its bundle from it.
`prose-sha` and checkpoint minting stay on the undated clean prose.

## Borrowed history for new-model trials (author ruling 2026-12-12)

Models retire months after they arrive, and a new model is not a uniform improvement,
so a new reader has to be tried on chapters the author can still read fresh, not only on
ch1–3. Reading Volumes 1–2 first just to reach Volume 3 is not required for a trial.

`capture_dag.py --lane MODEL:PERSONA --borrow-from DONOR` (one lane only) calls MODEL and
writes to `<MODEL>-on-<DONOR>/dag/<PERSONA>/`. For any earlier chapter the lane has not
read itself, WHAT I SAID and the LEDGER deltas come from DONOR's own lane with the same
persona. The lane's own gates win wherever they exist, so reading forward from a volume
start leaves only earlier-volume gate blocks and the ledger borrowed. The prompt is
unchanged ("your own reactions"): at the first chapter it is byte-identical to the
donor's native prompt. Gate headers record `(borrowed from DONOR chNNN..chNNN)`.

Borrowed reads are not expected to match native reads; they show how the model reads.
The `-on-` lane is not on the roster, so `capture_stats` leaves it out of panel totals
(inspect with `--model`). First run: `gemini-4-neon-on-gpt-5.6-sol`, romance-graduate,
ch52 Missed a Spot (CAPTURE 10, NEXT 10; $0.19).


**Pending experiment: ergo at moderate thinking (author 2026-12-21, deferred).** The author found helium (direct, default thinking) gives consistently correct craft and pacing notes, and hopes ergo can match it. First test, ch50–55 rom-grad-bicurious from ergo's own history (`split-experiments/ergo-medium/`, $0.43; removed 2026-12-27, in git at `52a67df2`): `--effort medium` did not raise ergo's reasoning (low used more reasoning tokens in five of six chapters; Bedrock appears to ignore or remap the effort word), and medium gave fewer craft notes than low. To do: a fair comparison with helium on the same persona and history (helium reading ch50–55 as rom-grad-bicurious from ergo's history), and a probe of an explicit reasoning-token budget for ergo.


## Volume progress and the ENDING score (author ruling 2026-12-24)

A reader holding a book always knows where she is in it (an e-reader's percentage, a paperback's thickness), and that changes how she reads: a slow chapter at 20% gets patience it does not get at 95%, and a volume's last chapter is judged as an ending. Before this ruling the capture prompt gave no position, so a closer was read as one more chapter.

- **Progress line.** For volumes listed in `[capture].progress_volumes` (`ensemble-config.toml`), every chapter block carries a line above its header: `===== VOLUME THREE · chapter 23 of 24 (96%) =====`. A volume's last chapter adds `· the last chapter of this volume`. On for Volumes 1–3; **off for Volumes 4–5**, which are still being drafted and would give a moving denominator. Add a volume to the list once it is drafted through.
- **The volume file (revised the same day).** The chapter read at a volume's last chapter carries no extra ask, so its reaction stays about the chapter (the first ENDING-in-gate reads, ch078 on 2026-12-24, leaned toward the volume). A second call follows, written to `gate-chNNN.vol.md` beside the gate (it sorts right after it): the same memory and chapter, the reader's own gate as her previous turn, then **the next volume's jacket** (the buying moment; none if that volume has no packet yet, recorded in the header) and the volume question, which states the volume's span ("Volume Three ran from chapter 55, Missed a Spot, to chapter 78"; added after the first run, when two lanes judged Volume Two chapters as part of Volume Three). It returns a VOLUME REACTION (about 200–400 words: the volume against its jacket's promise, which stretch carried and which sagged, what pulls her into the next) and two scores: `ENDING: 0-10`, how well the last chapter closes the volume and makes her open the next, and `VOLUME: 0-10`, the volume as a whole. No preview chapter of the next volume: it would score that chapter instead of the close and duplicate its own gate. `--fresh N` reruns both calls.
- **The volume file is a side record.** It is never carried forward into later reads' memory (a possible later era, untested), never counts toward staleness (its header says `volume chNNN`, not `gate chNNN`), and is never counted as a chapter gate (`capture_gate.is_chapter_gate`: only `gate-chNNN.md`; `capture_stats`, `almost_stopped_audit` and `backfill_prose_sha` filter by it). `renumber_gates` moves and retires it with its gate. `chronology.html` shows it as part of the final chapter's capture, its scores on the lane label.
- **vol-ask v2 (author 2026-12-28).** The v1 question ("which stretch carried and which sagged") presumed a sag, so every reader named one, and the notes mixed chapter, passage and pattern complaints. v2 makes "none" a full answer; asks, for each stretch that lost her, whether her own reaction at the time registered it (`then`) or only the look back (`hindsight`); sorts it by kind (`chapter`, `pattern`, `passage`) and severity (`skim`, `pause`, `quit`); and asks for shapes that repeated *and built*. Two parseable lines precede the scores: `SAG: <chapters> | <kind> | <severity> | <then/hindsight> | <what>` (one per stretch, or `SAG: none`) and `BUILT: <chapters> | <what>` (or `BUILT: none`). The header carries `vol-ask-v2`; files without it are v1 and not comparable on sag counts. Why: the volume note is the instrument for structural loops (a shape each instance of which scores well alone), and a loop claim needs cross-vendor convergence on a *pattern*, which v1 could not separate from prompt pressure.
- **Gate fields split (author 2026-12-29; `core-chapter-v3.md`).** ALMOST-STOPPED now means only the moment the reader nearly left for good; it had been carrying exit moments, stretches that ran long (Sonnet's "none. X ran long") and peak lines (MiniMax, DeepSeek's "not a stop"). Three fields follow it: `DRAG` (a stretch that ran long or was skimmed, or none), `AGAIN` (a return to something an earlier chapter gave, named with its chapter, built or wore, or none: short-range loop detection) and `PEAK` (the line that hit hardest). `capture_gate.parse_fields` knows the labels. The prompt-sha changes, so ALMOST-STOPPED base rates (`:704`) do not carry across to gates read under it; first trial on Fed (ch18) against its existing gates, same prose.
- **Era tag.** A gate read with progress carries `progress-v1` in its header. The line is in the user prompt, so the system prompt-sha does not change; `capture_delta.py` folds the tag into the prompt identity, so a progress read is never counted as a test-retest pair with a pre-progress read. The first progress re-read of a chapter therefore mixes the edit with the prompt change: say so in the read-out.


## Inactive lanes removed from the tree (author ruling 2026-12-30)

Lanes off the default roster went out of date and still fed `rg`, `na.py --category
capture-panel`, `praise_check`, `friction_check`, `capture_stats` and `chronology.html`.
Only the `[capture].default_lanes` stay on disk, plus one exception:
`gemini-helium:sapphic-reader`, which is named for volume closes and Randi–Vee chapters and
needs its own history.

Removed, last in git at `1fa332f1`: every lane of `gpt-5.6-sol` (with its
`queer-sensitivity--volume.md`), `gpt-6.2-sol`, `gemini-3.8-flash`, `gemini-4-argon` and
`muse-ember-1.1`; and the extra personas of current readers: sonnet fsog-refugee and
poly-romance; deepseek fsog-refugee, hetero-man, poly-romance, rom-grad-bicurious,
rom-grad-straight, romance-restless and romantasy; ergo rom-grad-bicurious; minimax
sapphic-reader. The roster itself is unchanged: an on-demand lane can still be named, but
restore its gates first (`git checkout 1fa332f1 -- reviews/capture-panel/<model>/dag/<persona>`)
or it reads without its history. `split-experiments/` was not touched.
