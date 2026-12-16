# Triage — The Outlier (line audit, 2026-08-02)

Sentence-by-sentence consistency/logic audit (`audits/line-audit/outlier.md`).
4 findings: 2 fixed, 2 left standing.

## Fixed

- **Cassie's blind verdict named specifics the graph can't show** (:79) —
  "One holding company, a stack of loans" wasn't derivable from a point's
  position, and sourcing it to her data-pull implied she'd seen the name.
  Now "One company, that size, everybody cut anyway" (author's wording) —
  her read comes entirely off the point's visible size, which also credits
  Randi's graph (size encodes scale; only companies could apply).
- **Drill-down silently changed what a point is** (:45) — counties-as-points
  switched to companies-as-points on "pulled up her own," inviting a brief
  misread that Randi's *county* was the outlier. Now "pulled up the companies
  in her own county" (author's wording, tail retained — "driving now" and the
  aiming clause stand).

## Left standing — do not re-litigate

- **"The laptop" at :89** (definite article, no named owner) — stands; the
  beat is the gesture (Vee taking over Randi's machine), context carries it,
  and naming the owner adds bookkeeping to a sentence about the hands.
- **Closing image's literal mechanics** (:95 — closed laptop displays
  nothing; the point "goes back" twice) — stands as deliberate figuration:
  :83's return is Randi's keystroke, :95's is the camera's; the image lives
  in Vee's head, not on a screen. Register already triage-protected.

Also: chronology `present:` corrected to include Cassie (on the page through
both panels).

---

# Triage — The Outlier

*Cold-read panel: claude-fable-5, claude-opus-4-8, gpt-5.5, gpt-5.6-sol (all read after {{All the Time}}). Feedback pass 2026-07-29; the panel's reviews predate the 2026-07-28 surprise-legibility edit (25516df).*

## Confirmed positives — protection, not praise

Any later edit must not damage these:

- **Randi's stillness** — "Not a motion — the withdrawal of motion." All four models singled out the bodily precision of the shock (color, breath, hand frozen on trackpad); fable-5 called it the best thing on the page.
- **"Cheating bastards" landing wrong** — all four heard the register as intended (intimate, first-time, not stranger-aimed). The two-words-no-clause discipline holds (see `meta-note-outlier.md`, hinge line).
- **Cassie's flat delivery** — "My dad got laid off in 2020" ("no handle left out") and "didn't carry things into rooms she meant to walk out of," quoted admiringly by all four. "Right and doesn't know how right" (opus); "the book's plumb line" (fable-5).
- **Vee's protective silence** — "somewhere to put her hands" quoted by three models; the invented exculpating story read as "her whole tragedy in one paragraph" (fable-5), "love as suppression of evidence, mirror-inversion of Randi's love-as-extraction" (opus).
- **The heat-0 pivot** after two intimacy chapters — all four called it earned.

## Fixed

- **Randi's shock read as old knowledge, not surprise** (3 of 4 models refused to grant her ignorance). Ruled and fixed **2026-07-28** (commit 25516df): discovery beat added (the fast-then-slow double read), curse gloss recast from "floor under it" to first-time rawness. Full ruling in `meta-note-outlier.md` § "She didn't know" — do not re-litigate, do not restore the floor-under-it phrasing.
- **Lecture a touch schematic; "the exception often proved the rule" the thumb closest to the scale** (opus; gpt-5.5 softly). Fixed 2026-07-29: the proverb clause cut — the one time the professor spoke in idiom rather than method. The set-aside clause (load-bearing for Vee's later move) stays. Companion ruling: the stats-mirror discipline is (1) the professor delivers method, never meaning; (2) Vee's misfiled transcription is the punchline; (3) the lecture stays subordinate to a social beat. One-in-four reviewers getting the running joke is the intended hit rate; consensus legibility would mean it's too loud. The same discipline governs Dr. Marsh in spring.
- **Cassie's "Told you" cut; Randi's reply recast** (scene-review pass 2026-07-29, author ruling). "Told you," however mild, breached the never-a-crow rule (`meta-note-outlier.md` § Cassie) — and it's more Cassie to spend no words on Randi; her satisfied face is her entire statement. Randi's second-person reply ("You told me the country…") also read as engagement with Cassie, off the asymmetric-enmity canon (Cassie is not a player in Randi's exchange). Replaced with one line aimed at the data: *"The country isn't my county," Randi said.* — concession and stake in the same breath, no address.
- **"She knew whose it was." replaced** (2026-07-29, author's line). The sentence had no clean antecedent and told what the surrounding prose already showed. Now: *"There could be no other Miranda."* — the recognition as felt certainty (no deduction), with Vee's aspiration register in it (Randi as one of one); reader-only second register: the girl and the company are one name. Completes the Miranda toll 61→65→67 (entity → remembered name → verdict).
- **Name-origin contradiction with the {{See You Later}} name-bit fixed** (2026-07-29, author ruling). "the name Randi had been given and filed down" read as Randi coining her own nickname, against the bit's "my parents had a sense of humor." Ruled: the parents named her Miranda and deliberately called her Randi — the joke theirs, the routine her pre-emption (recorded in `meta-arch-randi.md` § Aliases). Line now: "…the long formal version on the chapter paperwork of the name her parents had given her and then, with a sense of humor, shortened to something a person could stand to answer to."
- **Style pass** (linter, 2026-07-29): second figurative "weather" cut (line ~53); "small" dropped from "a small shift" and "a small nod." Remaining hits acked with notes in `style/style-allow.toml`; scene scans clean.
- **Author line-read pass, 2026-07-29** (post-panel):
  - **PPP gloss extended for non-US/younger readers** — now "the government money that was supposed to keep people on payroll — forgiven on the employer's say-so that it had." The self-certification clause is the one mechanism a cold-to-PPP reader can't infer, and it's what makes "Cheating bastards" a moral verdict with no court behind it. One clause, once, at the teaching moment — inside the "gestural, never forensic" ruling (`meta-note-outlier.md`). Deliberately **excluded**: "and mostly didn't" — the verdict belongs to Cassie's thesis and the graph, not the narration; front-loading it would pre-refute Randi and editorialize.
  - **"and already checked" cut** from Cassie's thesis line — premise leak: the project's engine is belief proven later by the data; she hadn't done the work yet. "She said it like a fact she'd looked up, which she pretty much had" stands (headlines-vs-data: absorbed the national coverage, hadn't run the numbers).
  - **"no weight on it" cut** from the laid-off line — the fact has enormous weight; what Cassie withholds is the plea. "No handle left out" carries the whole image.
  - **Aggregate sentence: metaphor collision + understated finding fixed** — "the loans came down and the payrolls barely moved" had *down* meaning more money one clause after *up* did, and "barely moved" understated the scene's own verdict ("everybody cut anyway") and the real data (negative time-correlation; loan-heavy counties cut regardless). Now: "The money went up; the jobs went the other way. County after county, the loans landed and the payrolls fell anyway." Cassie's aphorism "It went up, it didn't go down" stands as the only vertical — money to the top, never down to workers.
  - **Fault-line beat restructured** — the old "Randi didn't answer it / Vee didn't answer it either / glad when it moved" presumed an argument before Randi had spoken. Now: Cassie's fact → Randi's counter and "We'll see" (verbatim, repositioned) → Vee's sensing paragraph, so the tension is reader-visible before Vee reacts to it. Vee's beat gains the seating geometry ("the laid-off father on her right, the loans on her left") and loses "glad when it moved" (no stall left to be relieved about).

## Left standing — do not re-litigate

- **"Randi had no idea she'd been looked at" stated flatly** (gpt-5.6-sol only: narration asserts what Vee can't know). **Author ruling 2026-07-29: kept as-is.** The guard-down state is canon and *the measure* of how real the wound is (`meta-note-outlier.md` § the gaze); the flat assertion is part of the tables-turned charge the other three readers loved. Acked in the linter (`look-at-her` — literal gaze mechanics, not the appreciation tic).
- **tag → company name "a little neat"** (gpt-5.5, lone, and they bought it). Working as designed: the tag is Randi's own labeling convention — her name rendered as the villain-tag by her own visualization (`meta-note-outlier.md` § MIRA). *(The reviewer saw the earlier pairing `MIRH` → Miranda Holdings, LLC; renamed 2026-09-13 to `MIRA` → Miranda Interests, LLC on an entity-collision finding — `meta-legal-entity-clearance-miranda.md`. The ruling is about the convention and carries over unchanged; the replacement tag was required to stay equally inert, which is why candidates spelling `MIRA` were rejected.)*
- **Closing image leans "a half-inch" toward telling the moral** (fable-5, lone, "but it earned it"). Working as designed: the closing outlier-image deliberately carries the reader-ahead instead of the narrator (`meta-note-outlier.md` § register).
  - **Re-examined 2026-10-08 (explain-audit, Vol B). Ruling unchanged; the evidence behind it has moved and "lone" is no longer accurate.** Three readers now converge on `:95`'s *"easy to see if you knew to look for it, invisible if you didn't"* — `claude-opus-5`·romance-graduate (CAP 9, *"the one place the book leaned over and tapped the glass for me, and I didn't need it. I'd already seen it. Don't do that again"*), `claude-opus-5-5`·romance-graduate (CAP 7, *"What I didn't like was that last paragraph… Yes, thank you, I got the message"*), and `claude-fable-5-1`·romance-graduate (CAP 8, *"The one place I felt a thumb"*).
  - **It survives anyway, on the praise test** (author ruling 2026-10-08: a protected passage is still auditable; what retires a candidate is the *flagged language itself* being repeatedly praised). The exact clause is praised by name in four cold reads — `claude-opus-5` *"a gorgeous piece of work"*, `kimi-k3` *"That's not just this chapter. That's the whole book"*, `glm-5.3` *"the standing symbol"*, `gpt-5.5` *"made me cold"* — and **adopted into four checkpoints** (`kimi/ck-ch040`, `glm/ck-ch040`, `glm`·romance-graduate `ck-ch050` ×2) **and into the `core` ensemble's claim set for `ck-ch050` and `ck-ch060`.** Readers carry it as the book's standing symbol for every secret in it; it is the most-adopted sentence in the corpus.
  - **The pattern is instrument- and persona-shaped, not a quality verdict.** All three objections are `romance-graduate`, all Claude-family; the praise is concentrated in the **cold-read** lane and across other vendors. Sharpest datum: **`claude-opus-5` calls it gorgeous in its cold read and taps-the-glass in its capture gate** — same model, two instruments, opposite verdicts. The line appears to read as *symbol* to a reader working on craft and as *thumb* to a reader working on pull.
  - **Unsplittable, unlike `lesson:145`.** There the triage quoted the tail and the complaint named the head, so a cut existed. Here the praised span and the flagged span are the same words, and the clause is the title's payoff and the chapter's last line. Do not reopen without new evidence of a *different* kind.
- **"Worst point in the county" pushes slightly hard** (gpt-5.5, lone, self-dismissed). Taste; not actionable.

---

# Triage — The Outlier (line edit, 2026-08-12)

True line-edit pass (`audits/line-edit/outlier.md`), cold-read-enriched (7-model panel mined for line-level praise/criticism). 19 craft findings + 1 reader-bonus. Fifteen applied, four left standing. Full ruling list in the report's `## Author rulings` section.

## Applied (summary)

Near-all one fault — an exact beat, then the same beat a degree less exactly. Cuts: the closing hundred-thousand image reprise at :83 (kept only at :95); the second stillness simile ("stops breathing") at :55; the triple "watched" collapsed to one lens at :83; the four-"know" pile at :63 (+ "before she **understood** she was reading it"); the "handed/hand" collision at :93 (handed→**dealt**); Vee's three-appositive CV at :31 (kept "economics major"); Randi's redundant "the proof" at :45; the panel-one button trimmed to "and drank nothing" at :33; the middle slide-click at :11; "the coffees after" at :17; "and complex" at :11; the professor's "flat, weatherless"→**"rote"** at :11 (freeing "flat" for Cassie's reader-praised voice-print); the doubled "Randi thought" at :25; "thin," from :29; "glass" from the middle glass-room at :39; the doubled gloat-denial at :41.

## Left standing — do not re-litigate

- **Doubled "checking" in the tire simile (:11)** — *"checking the deck like a man checking the pressure in a tire."* The repeated verb is the simile's hinge (checking X like a man checking Y), not a slip; opus quoted it approvingly. Register, kept.
- **The professor-callback clause at :49** — *"the kind of point the professor had named at the front of the cold hall."* It reads as pre-explaining the diptych plant, but it is the **grammatical spine** of the fragment (the noun "up and to the right, alone in the white" describes); cutting it leaves modifiers with no landing. Kept whole. (`Well off` = *far off*, off :47 "off on its own" — noted the faint *well-off/wealthy* ghost; left.)
- **"something a person could ___" ×3 (:63 / :75 / :89)** — the frame recurs, but each instance is anchored: :63 is the **ruled name-origin wording** (See You Later fix), :75 is inside the **reader-praised two-words anatomy**, :89 extends the **reader-praised hands motif** (:87 "somewhere to put her hands"). Loose connective phrasing, not a distinctive image; kept all three.
- **"There could be no other Miranda." (:65)** — gpt-5.6-sol (lone, soft): over-confirms a link the scene just closed. Kept: it is the **verdict beat** of the designed Miranda toll (:59 entity → :63 remembered name → :65 verdict, `meta-note-outlier.md`), carrying Vee's certainty + the "Randi as one of one" register, not the information (which lands at :63). Prose gives *thin* prior setup — "Miranda" appears nowhere before this scene (only the implicit See You Later pun bit, :39) — so :65 is not redundant with earlier chapters.

## Style-linter (three hits `--ack`'d, prose unchanged)

Edits re-fingerprinted two previously-accepted hits; all left standing, prose intact: `held-past` :71 ("a beat too long/too level" — pre-ruled IGNORE #61b, reader-praised); `there-was-were` :83; `x-not-y` :93 (the kept hedge). Notes in `style/style-allow.toml`.

---

# Triage — The Outlier (author query, 2026-11-08)

## Left standing — do not re-litigate

- **"Cheating bastards" stays plural (:73); `:75`'s plural anatomy stays too.** The question was whether to make it singular, and if it stays plural, who besides her father it means. **Author ruling 2026-11-08: unchanged.**
  - **No second person is meant.** The plural is the cover: it puts *my father* among the company and the people behind it ("one company under another", :63) so the words can be said at all (`meta-note-outlier.md` hinge line; `meta-condensed-outlier.md` "the plural blurring *my father* into strangers").
  - **The singular is too specific.** It would name one man and turn the cover into an admission. Cassie could no longer take the words as agreement (:77). It would also orphan :75 ("no *these*, no *those*, no clause to fold the plural down").
  - **Reader evidence (capture v3, ch36).** `gpt-5.6-sol`·romance-graduate read it as designed: *"came out ragged and plural because she could not yet say* my father*. She had to put him among strangers."* `claude-opus-5-5`·romance-graduate went looking for a second target: *"It's plural, and the book makes a little fuss about the plural. Is that the father and the mother?"*
  - **The opus misread is one lane and stands.** The considered alternative was to keep the word and lighten :75 so it stops pointing at the grammar. It was not taken.

## The trio sentence (author 2026-12-14)

`:17` "They'd been a three since September — the middle seat Vee's without discussion, the texts that assumed the other two." → "No one had to propose the three of them: the middle seat had been Vee's since September, without discussion." Structural run 2026-12-14 (vol2 C3 / vol1-2 C4): the trio read as settled friends, against `forward-and-backward.md:45` "You've never said ten words to her." The group now forms from where they sit. Kept the praised "middle seat… without discussion" (deepseek-pro authorship audit, deepseek capture); "the texts that assumed the other two" cut, over its one authorship-audit quote.

## Split — 2026-12-16

Panel one moved whole to {{Cluster}} (`cluster.md`, Mon Nov 2, author ruling): the
protected positives above that quote panel one ("My dad got laid off in 2020" / "no
handle left out", "didn't carry things into rooms she meant to walk out of", the trio
sentence) now live there, unchanged, and keep their protection. This chapter opens on a
one-sentence recall: "The project had been running since the first week of November,
Cassie's numbers into Vee's model into Randi's pictures, and Randi still meaning to show
them what her father's loans had done." The recall carries the father's loans so "There
could be no other Miranda" still lands without panel one. The diptych and its rhyme with
{{See You Later}} (`meta-note-outlier.md`) are knowingly given up.
