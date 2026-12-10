# Style sheet — *With a Long Spoon*

*The copyedit's book of rulings. Built as the copyedit runs (Pass 1 rulings from
the Pass 0 harvest in `style-sheet-candidates.md`; more added per chapter during
Pass 2). Every entry is an authorial decision — a copyeditor (human or agent)
enforces these, and flags anything not yet ruled rather than inventing a rule.*

## Conventions

### Punctuation

- **Em dash, spaced (` — `)** for pauses and pivots, in narration and inside
  speech: "the money in the grain — and the weight of it." House default.
- **Em dash, closed-up (`word—`)** *only* for broken speech: cut-offs and
  trail-offs ("So you've never—"), resumption after the cut ("—and his phone
  goes"), and speech interrupted by an action beat then resumed ("the—" she
  rolled her hips "—interrogation"). The dash severs the word, so no space.
  **The closed-up form extends to narration and interiority trail-offs** —
  a free-indirect or interior-thought sentence that breaks off ("how could
  she possibly—", "*He is also—*") closes up the same way; the break, not
  the quotation marks, is what triggers it. (Ruled 2026-08-02.)
- **Never dash + comma** (`—,`). The dash ends the fragment; the comma goes.
- **No en dashes** in prose.
- **Ellipsis: the single character `…`**, closed up to the preceding word, space
  after ("used to… and"); leading ellipsis attaches to the following word
  ("…Does he have a brother?").
- **Typed forms in source; typeset at build (author 2026-12-09).** The source is
  written as the author types it: `...` for `…`, `--` (or `---` inside a line)
  for `—`, keeping the spacing the dash rules above call for. `build_epub.py`
  converts them, before it smartens quotes. **Never normalize the source:**
  rewriting a sentence re-arms its lint acks, breaks the quotes rulings anchor
  to, and marks the chapter changed for the capture gates. Either form may
  appear in the source; both are correct.
- **Quotes/apostrophes: straight in source; smartened at typesetting.** Source
  files use `"` and `'` throughout. Typesetting proofread must check *leading*
  apostrophes, which naive smartening flips backward (`'em`, `'til`, `'90s`).
  (Ruled 2026-08-02.)

### Hyphenation

- **General rule — the grammar split**: hyphenate compounds when attributive
  before a noun; open as noun or predicate. "A white-tie ball" / "he stood in
  white tie" · "white-gold bracelet" / "white gold at her ears" · "right-hand
  column" / "his right hand" · "barely-there satin" / "it was barely there" ·
  "too-warm house" / "the house was too warm" · "department-store navy" /
  "cross a department store" · "try-on bench" / "to try on later" ·
  "late-morning light" / "by late morning." (Ruled 2026-08-02; the corpus
  already followed this — recorded so a copyeditor doesn't relitigate it.)
- **Measure compounds — house exception, always hyphenated**, noun and
  adjective alike: *half-second, half-inch, half-step, quarter-turn* ("she
  held it for a half-second," "turned her cup a quarter-turn"). Deviates from
  Chicago/MW (which open the noun) in favor of the book's established voice.
  Extends to the like: *half-degree, half-size, quarter-inch* etc. The
  **phrasal form with an article stays open** ("half a second," "half a
  degree") — it's a different construction, not a variant to normalize.
  (Ruled 2026-08-02.)
- **Coined color/quality compounds are exempt from the grammar split** and
  keep their hyphen in every position — *wine-dark, cocoa-brown, gray-gold,
  oyster-pale, heart-stopping, worn-in, keyed-up, dark-haired, round-faced,
  pencil-mark* and their kin. These read as fused voice-coinages (the
  wine-dark-sea pattern), not attributive compounds with a natural open
  predicate form. (Ruled 2026-08-02.)
- **Deliberate compound coinages** are a voice feature and exempt from the
  grammar split — see "Deliberate compounds" below.

### Numbers

- **Spelled out in narration**, always. **Digits only inside depicted
  text/artifacts**: a phone screen (11:52), a written note (*Come over Friday
  at 7.*), a slide (25%), a route number as signage-speak (out by 460), a year
  in dialogue-as-fact (2020). (Ruled 2026-08-02.)
- **Clock times — `a.m.` / `p.m.` lowercase with periods** (Chicago; ruled
  2026-08-09, first instance `all-the-time.md:125`). Prefer the book's
  established *o'clock* / spelled-out forms in narration; reach for `a.m.`
  only in dialogue, and only where a bare hour would be ambiguous (a student
  naming a morning class in a scene that also names an evening one). **Never
  pluralize the abbreviation** — recast to the singular (*her eight a.m.*,
  not *her eight a.m.s*). Small-caps AM is not used.

### Italics

- Three sanctioned uses: **emphasis**, **interiority** (unspoken thought,
  including the mother's voice), and **quoted written text** (texts, notes —
  emoji allowed there and only there).
- **Terminal punctuation — the Chicago rule** (ruled 2026-08-02): for
  **emphasis** on a word or phrase, the comma/period belongs to the sentence
  and sits **outside**, roman ("He takes *forever*."). For **interiority,
  recalled speech, and written text**, the span is an utterance that owns its
  punctuation, which stays **inside** ("*here it comes,* she thought";
  "*Come over Friday at 7.*"). A span that is a **complete sentence set
  entirely in italics** keeps its period inside ("*Edna Mode.* You just
  straight-up left." · "*Gesso.*"). Decidable from context every time, same
  shape as the facedown test.
- **Question marks in interiority — the voicing test** (ruled 2026-09-20):
  an italic interior or recalled line that a person would *voice* as a
  question takes a `?`, inside the span ("*is this one mine to take?*",
  "*Had he minded?*"). Flat only where the page marks it as not really asked
  — rhetorical, a glossed laugh/gesture, or recalled **Cassie**, whose
  statements-in-question-shape are hers by design. Same rule as dialogue
  (Bible, Global Craft Rules); the linter `flat-interrogative` now sees
  italic spans as well as quoted ones.

## Word list (A–Z)

Each entry: canonical form — ruling and date.

- **Chi Latte** — invented coffee-shop name, Greek-letter pun. Do **not**
  "correct" to *Chai*. (2026-08-02)
- **facedown** (adv. and adj.) — closed, per Merriam-Webster, including in
  dialogue commands ("Facedown," he said — elliptical adverb). **"face down"
  open only where *face* is the literal noun or the verb**: "put her face down
  in the covers," "turned to face down her body." The noun/verb test decides
  every case. (2026-08-02)
- **faceup** (adv. and adj.) — closed, mirror of *facedown*, same noun/verb
  test: "the phone lying faceup" but "tilted her face up." (2026-08-02)
- **high school** — open, incl. attributive (MW). (2026-08-02)
- **one-piece** (n., the swimsuit) — hyphenated. (2026-08-02)
- **part-time** — hyphenated in all positions (MW). (2026-08-02)
- **post-war** — hyphenated; house deviation from MW's closed *postwar*.
  (2026-08-02)
- **sing-song** — hyphenated; house deviation from MW's closed *singsong*.
  (2026-08-02)
- **lamplight** — closed (MW). (2026-08-02)
- **redheaded** — closed (MW). (2026-08-02)

## Deliberate compounds (do not "fix")

The prose coins hyphenated compounds as a voice feature — *not-knowing*,
*too-much* (as noun), *being-looked-at*, *the-i-built-it-that-way* chains.
These are intentional; the copyedit checks only that a given coinage is
internally consistent where repeated, not that it matches a dictionary.

## Names (from the Pass 0 inventory — canonical spellings)

Vee / Vivienne Thorne · Pace · Randi · Cassie (Cass) · Sondra · Sheri · Meg ·
Kayla · Brooke · Christine · Theo · Pat · Harrison · Wilson · Dunn · Carter ·
Danny · Dr. Marsh. Places/brands as spelled in the legal pre-sheet
(`meta/meta-plan-legal-read.md`).

## Open items (candidates awaiting a ruling)

*None — all Pass 0/1 candidates ruled as of 2026-08-02. New candidates surface
during Pass 2 (per-chapter enforcement) and get ruled as they arise.*
