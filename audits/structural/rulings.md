# Structural edit — author rulings

*Rulings on findings from `tools/structural_edit.py`. The reconcile stage reads
this file. Standing standards apply to every volume; per-finding rulings name
the target and finding id.*

## Standing standards

- **Every volume satisfies and hooks** (author ruling 2026-11-19). A reader must
  be satisfied at the end of each volume, and the volume must end with a hook
  into the next one.
- **Architecture docs yield to later rulings** (author, 2026-11-19). The plot has
  changed and the author has overruled `meta-arch-*` often; the chronology and
  dated rulings win.
- **Weighing the structural editors against the capture panel** (author ruling
  2026-11-22). The two instruments see different things, so trust each where it can see:
  - **Repetition, templates and echoes across chapters: the structural editors.** A
    capture reader holds the earlier chapters only as a fact checkpoint plus the raw
    prose since the last decade boundary (`tools/capture_dag.py:9-12`), so a sentence
    or scene shape repeated from outside that window is invisible to it. A high capture
    score is not evidence against a repetition finding.
  - **Momentum, and whether a reader stops: the capture panel,** read as each reader's
    z against her own mean and her ALMOST-STOPPED/WHY lines. Raw CAPTURE scores sit
    near the ceiling and rise with position in the volume (Vol 1: 7.8–9.8; r = 0.45
    with chapter number), so a low score is signal and a 9 against a 10 is not.
  - **Macro allocation** (how much of a volume one object or thread takes): **the
    structural editors only.** Capture can show no single chapter loses the reader,
    nothing more.
  - **Both agree: act — but not on a breather.** Structural drag of 2+ editors on a
    chapter whose capture z is also low is the strongest signal either instrument gives,
    **only when the readers' stops name what the editors name.** A breather that widens
    Vee's world (friends, the floor, the pool), with NEXT high and no ALMOST-STOPPED about
    that world itself, scores low on capture because it has no heat, not because it stalls
    (author ruling 2026-12-13). {{Water Wings}}, {{What to Wear}} and {{Kernel}} are
    breathers of this kind, and readers praise them for widening her world.
  - **They disagree on a pacing or sag claim:** check whether the finding is really
    repetition (then the structural read stands) or local momentum (then capture
    stands). Structural editors read a whole volume in one sitting and are prompted to
    find problems; their read stands for the binge reader, not the chapter-a-night one.
  - Neither instrument is calibrated against people. A human beta round is the test
    that weights them.

- **Useful feedback or a focus group? Triage every finding before it reaches the
  author** (author ruling 2026-11-28). Blind editors and simulated readers all push
  the same way: more legible, more explained, more even, every setup paid. Followed
  without judgment, that pressure sands off what the book is for — its withheld
  interiors, its quiet chapters, its deferred payoffs. Every finding gets one label:
  - **reading-failure** — the page led a reader to a false belief or a confusion the
    book does not intend (the tables merged with the bench). Act, at any editor count.
  - **fix-not-landing** — the finding names something an earlier fix was meant to
    answer, and the editors do not quote the fix, or misread it. Act on the fix.
  - **editor-prior** — the editors converge, but no cold read and no capture
    ALMOST-STOPPED shows a reader feeling it. The editors read a whole volume against
    a standalone template; the readers report what reading it felt like. Record it;
    act only with new reader evidence.
  - **different-book** — complying would break the thesis, a dated ruling, or a
    POV/interior rule (tell Vee, explain Cassie, open Randi's interior, make every
    chapter hot). Record the ruling once; do not relitigate it.

  Tests behind the label: (1) failure of reading, or wish for a different book? (2) do
  the readers feel it, or only the editors? (3) did the fix register — do they quote
  it, and if they quote it and still want more, the disagreement is with the design,
  not the execution; (4) would complying break the thesis; (5) does the fix push the
  book toward evenness — the volume needs its quiet chapters the way sound needs
  dynamic range and a painting needs dark so the light can show. **Recurrence is not
  severity:** a finding that returns after a ruling, with no new evidence, is the
  template speaking. **Editor severity is a ranking within one letter, not a weight**
  (see the diagnose prompt): never carry it to the author as importance.

- **Two standing notes on reading the editors** (author, 2026-12-14):
  - **Secondary-cast drag is template pressure.** The editors complain of drag in chapters
    built around secondary characters (Meg and Kayla, Cassie) and then ask for more of
    those characters. Read such a drag finding as the template, not as signal.
  - **A consensus finding counts only when its editors name the same problem.** Sharing
    chapters, characters or a theme is not agreement. The consensus matcher enforces this
    since 2026-12-15 (pairwise judgments, cliques not chains, every member signing the
    shared statement with a verified quote; `tools/structural_edit.py`).

## Volume 1

- **vol1 C1 — the soft ending** (dress and induction build, Rock closes on
  contentment): **defect** (author ruling 2026-11-19).
- **vol1 C1 (2026-11-20 consensus) — debrief stacks:** acted on; final ruling
  waits on a re-run of the structural editor. Actions: {{Remembrance}} (ch16)
  breaks the fitting stack from the Friday stack; the hike chain is cut to one
  full telling ({{Leave No Trace}} :295 keeps only Vee's read of his motive;
  {{What to Wear}} :31 narrates the shirt in summary). The dinner and Friday
  stacks stay: the Cassie/Randi gap is the arc.
- **vol1 C5 — duplicate final-chapter blocking:** fixed at `684efc00`
  ({{Nachtmusik}} :85).
- **vol1 C10 — Pace never uneasy about deceiving Vee:** acted on in
  {{Remembrance}} (he sees the disclosure, *"I could just tell her,"* and is
  steered off it into the gift logic); final ruling waits on the re-run.
- **vol1 C9 — the passcode paid without setup:** not a defect (author ruling
  2026-11-20). A loved one's birthday is a common passcode, and learning a
  girlfriend's birthday sits below the detail the book renders. No Nachtmusik
  cold reader flagged it; the finding came from the diagnose prompt's
  "paid without setup" priming.
- **vol1 C16 — the timeline read from scattered markers:** answered by the reader-facing
  date lines the book ships with (author ruling 2026-11-21; date lines per the 2026-10-25
  ruling). The editors read an undated manuscript; no prose change.
- **vol1 C2 — the climax with both orchestrators offstage:** designed and landing; no
  change (author ruling 2026-11-21). The Induction is Vee's own climax; the volume sells
  a plan she cannot see, not a knowing triangle. The Nachtmusik reunion is the means of
  the theft, and no current cold read finds it long.
- **vol1 C7 — Cassie becomes only a confidante:** already ruled; Cassie stays passive
  (author ruling 2026-11-21). Her warnings stay active about Randi, whom she sees and
  reads by cue; about Pace they are soft, since she has met him only at the coffee-shop
  meet-cute and knows him through what Vee tells her until Volume 3. She does not
  criticize Pace: that would drive a real wedge between her and Vee. Audit each Cassie
  chapter for its unheeded true sentence on those terms.
- **vol1 C8 — the Brooke/Standards threat planted and left untouched:** acted on
  (author ruling 2026-11-21). Brooke now recurs as an active constraint on Randi in
  {{Dear}}, {{Fed}}, {{Gone}}, {{The Induction}} and {{Nachtmusik}}. The exposure itself
  is Volume 2's ({{Inversion}}); in Volume 1 the threat is a tightening constraint, never
  a reveal. Final ruling waits on the next structural re-run.
- **vol1 C10 (2026-11-21 consensus) — Pace's POV slips into Randi's head:** the slip
  at {{The Bench}} :143 is fixed (author ruling 2026-11-21): cut to what Pace sees, *"a
  matching set, pale, expensive."* The bathroom handover to Randi's POV (sol's B13) is
  designed (`meta-note-the-bench.md:10`); no change.
- **vol1 C5 — the bench never used again, and gone from the bedroom:** acted on (author
  ruling 2026-11-21). In {{Fed}} Vee tells Randi about the one ungainly table among his
  spare Arts and Crafts pieces and takes it for his first design; Randi goes bright and
  leaves the table fast (opus's A7: the bench is in the room and Vee has seen it; sol's
  B3: the bench still shapes Randi, appetite and wound unsorted). Rock and Peekaboo are
  not touched. The bench's use waits for {{Vee on the Bench}}.
- **vol1 C3 — Pace's misreading of Randi the same beat each time:** {{Swim Lanes}} and
  {{Remembrance}} designed and landing; {{Portion}} fixed (author ruling 2026-11-21). At
  `portion.md:91` he had forgotten the table's conclusion (Friday stung her); now he sees
  she has never been with him like that, that it is more than Friday, and keeps silent
  out of respect for her pride. The rule is recorded in `meta-craft-pace.md` ("He sees,
  and chooses").
- **vol1 C4 — the Pace–Randi evenings run on a template; {{Gone}} adds little:** the
  ritual is designed (the music keys the woman, the deadbolt is her habit, and the
  {{Portion}} / {{Gone}} / {{Nachtmusik}} variations need a baseline); the repeated
  *wording* was the defect, concentrated in {{Swim Lanes}}, {{Remembrance}} and
  {{Portion}}. Acted on (author ruling 2026-11-21): Swim Lanes keeps the full arrival;
  Remembrance has the deadbolt go over unheard and the taillights taken by the cut;
  Portion has Randi an hour late, Pace in the shower, the playlist rolling on to
  *Violator*. Randi's arrival times to Pace vary (early, on time, late), against her
  always being early for Vee; when she is off time, someone remarks on it, and Pace
  never takes it as a slight. {{Gone}} stays (capture 8–10 on every lane); its
  three-in-a-row hand at his face is cut to the one at the confession (`gone.md:41`).
  B11 (sex restores equilibrium) and B15 ({{Nachtmusik}}'s reunion delays the phone)
  left standing: Nachtmusik is where sex stops restoring it.
- **vol1 C6 — Vee's line has no reversal:** the unbroken rise is the volume's design
  (*A Polite Invitation*; the stakes are the reader's foreknowledge, and her first
  reversal opens Volume 2 at {{Lesson}}). Acted on in part (author ruling 2026-11-21):
  the one cost she feels herself, the {{Sorority}} credit card, now presses inside the
  volume — {{The Induction}} opens alone in the dorm on the receipt lying unread on the
  heels' tissue, and January's books she doesn't know how she'll buy. No price is ever
  rendered. She pays it with her Christmas money, recalled at {{Across}}.
- **vol1 C1 — the Randi–Vee line never comes to a head:** the slow staircase is the
  design (the jacket sells a want Vee never lets herself notice; the threesome is a
  Volume Five payoff); Randi faces it in front of Pace at {{Remembrance}} ("Me") and
  {{Gone}} ("She got past me"); {{Nachtmusik}}'s phone is the irreversible triangular
  event. Acted on at the climax (author ruling 2026-11-21): on the second long step of
  {{The Induction}}'s walk the shoe catches her "firm as a hand," the buckle "where
  Randi's two fingers had been," and her nipples draw up tight; that is the second
  Cassie photographs (the black straps now in the frame). Walking out, her step catches
  on the shoes, and Cassie: "Careful. You'll get hurt." In {{Nachtmusik}} Randi reads
  the arousal in the photo and misattributes it: "Somewhere on that stage she had been
  thinking about him." Nobody notices; Vee doesn't know Randi has the photo.
- **vol1 C9 — the passcode reveal is not set up:** no chapter reader stumbled; the
  structural editors did. Planted (author ruling 2026-11-22): at {{Fed}} the waiter
  cards them and Randi takes Vee's license before Vee can ("Lemme see"), reads the
  date, and assigns her a sign — a Leo, "Leos never do anything in twos if they can do
  it in threes." No digits on the page. The failed first try at `nachtmusik.md:109`
  already shows the code was changed.
- **vol1 sol F10 — Meg, Kayla and Theo vanish after Chapter 12:** left standing
  (author ruling 2026-11-22). They return at {{Lesson}}, Volume 2's opener; the
  friend-world thinning as Vee's life bends is the design, and Cassie stays present
  through {{The Induction}}.
- **vol1 C5 (2026-11-22 consensus) — the Randi–Vee meals share one template:** the
  template is the design (author ruling 2026-11-22; `meta-plan-satc-tracks.md:13`).
  The repeated meal shows Randi habituating Vee to what is "normal" and lets the
  reader measure how the Vee–Randi relationship changes from one meal to the next,
  as the Cassie/Randi pairs measure the difference between the two friendships; real
  people also keep routines. The meals stay. **Act on the near-identical sentences:**
  most are mistakes or better cut (the goodbye hug at `see-you-later.md:129` and
  `dear.md:199`; the price-reading at `how-its-done.md:225` and `fed.md:53`). Randi's
  invented-story openers each do a job and stay unless a pass finds one that doesn't;
  they carry less weight than the meals themselves.
- **vol1 C4 (2026-11-22 consensus), Fed's induction decline:** Brooke's officers'
  meeting is real; Randi is not lying (author ruling 2026-11-22). The cookie-penance
  story stays, as fun and characterization. Capture readers suspecting a lie
  (glm, argon, `gate-ch018.md`) is a side effect, not a defect.
- **vol1 C7 (2026-11-22 consensus) — the heat sag after ch1:** acted on (author ruling
  2026-11-23). {{Tannin}}'s drive opens on {{The Bench}} in Randi's body (pain,
  begging, *There you are*) and breaks into the stats room; the new Oct 13 Pace/Randi
  chapter (`meta-note-colors.md`) carries the middle. No threesome is
  presented. Final ruling waits on the next structural re-run.
- **vol1 C15 (2026-11-22 consensus) — the forged message left on Vee's phone:** acted
  on (author ruling 2026-11-23). At {{Made-Up}} (`made-up.md:59-63`) Vee quotes it back
  to Pace ("does it still make you wish you were a dress?"), reads his still face as
  shyness, and keeps the thread so as not to make him look at it; she never raises it
  again. Randi reads the silence as impunity. The exposure is deferred by design to a
  second forged message after {{Gesso}}, found by Pace in Recently Deleted
  (`meta-plan-forged-message-reveal.md`). Final ruling waits on the next structural
  re-run.

- **vol1 C10 (2026-11-28 consensus) — Daphne's two accounts contradict each other:**
  designed; no change (author ruling 2026-11-28). Pace is trying, as an adult, to make
  sense of something he lived as a child playing at being an adult. The contradictions
  are inherent to that and stay on the page.
- **vol1 C2 (2026-11-28 consensus) — the quiet middle:** {{Water Wings}} stands (author
  ruling 2026-11-28). It establishes Vee's character and Cassie's friendship, and the
  volume needs its quiet chapters: if every chapter is hot the heat tires, as sound needs
  dynamic range and a painting needs dark so the light can show. {{What to Wear}} is open
  to revision.
- **vol1 C5 (2026-11-28 consensus) — Vee's academic ambition dropped:** deferred by
  design (author ruling 2026-11-28). Her research comes back in the summer. The book is
  busy and not about academics: they set the scene, they are not the story, and a
  recurrence in Volume 1 would be a distraction.
- **vol1 C7 (2026-11-28 consensus) — Randi's turn happens offstage:** designed (author
  ruling 2026-11-28). Randi's deep interior is rationed to a few places by design, from
  the beginning; more interior would rob the reader of Randi's lies to Pace and to
  herself.
- **vol1 C11 (2026-11-28 consensus) — Brooke shrinks into a scheduling device:**
  answered (author ruling 2026-11-28). Randi misses {{The Induction}} because of Brooke's
  executive board meeting (`nachtmusik.md:41`); that is the concrete cost. Brooke does
  not schedule it against Randi: the pressure on Randi is the system, not a person.
  Randi is fighting the system over who she is allowed to love and be — her parents,
  acceptable society, the sorority — and a malicious Brooke would make it personal.
- **vol1 C8 (2026-11-28 consensus) — Pace's consent ethic insulated from his deception:**
  designed; no change (author ruling 2026-11-29). The insulation is the thesis: his
  architecture lets him narrate self-interest as principle, and the skeptical reader who
  sees it is meant to (`meta-arch-bible.md:401`). Pace is poorly socialized, closer to a
  high-school boy emotionally; he sees Vee happy, is confused by Randi, and takes the
  scheme for a gift. Unease stays in the porch register (`meta-craft-pace.md:81`), on the
  page at {{Remembrance}}, {{Portion}} and {{Colors}}; he pays a cost in Volume 1 and it
  rises in Volume 2. A reckoning in Vee's presence is unavailable by rule: no Pace POV
  with Vee present unless she is unconscious (`meta-craft-pace.md`, 2026-11-28).
- **vol1 C6 (2026-11-28 consensus; C1 of the 2026-11-29 re-runs) — events retold to
  Cassie and Randi:** designed (author ruling 2026-11-29). The Cassie/Randi contrast is
  fundamental: what Vee gives each listener is the gauge of Randi's influence
  (`meta-plan-satc-tracks.md:260`). Three re-runs on the new diagnose prompt rate it
  moderate, and sol asks to keep the contrast: "How much of each retelling can be
  omitted while preserving the crucial contrast between what Vee gives Cassie, what she
  gives Randi, and what she keeps?" Standard: cut event summary only where it repeats a
  fact and adds no characterization; structure-level drag never justifies losing a fact
  or characterization. Passes under that standard: {{How It's Done}} (repeats cut, three
  characterization beats restored) and {{What to Wear}} (the invitation moved up so the
  recap answers "For what?"). Drag ratings moved within run-to-run noise: ch15's
  unchanged text read "some" in one run and "heavy" in the next.
- **vol1 C4 (2026-11-29 consensus) — the three brunches share one frame:** designed
  (author ruling 2026-11-29). Randi going first is the renewable license
  (`meta-plan-satc-tracks.md:212–226`): each story frames the disclosure it licenses.
  {{Dear}}'s talker frames "I liked listening to him"; {{How It's Done}}'s scarf grants
  permission to want and carries the band tell; {{Fed}}'s boy in a hurry sets up "He
  wasn't in a hurry" and Randi's "running on fumes" leverage. None moves after Vee's
  telling, and a gossip opener would not change the frame. Every story being a
  disappointing man is the design (`fed.md:71`). The frame breaks in Volume 2, where
  Randi "goes first until she doesn't need to" ({{The Practice Room}}) and Vee leads.
- **vol1 C5 (2026-11-29 consensus) — the {{Colors}} wax scene runs long:** designed
  (author ruling 2026-11-29). The wax and the talk are the chapter's long part by brief;
  each drop carries a story beat, and every capture gate is CONTINUE at 9–10. The
  office farce lands but ran one pun long (sonnet, muse): Pace's "parallel… larger
  friction moment" exchange cut, Randi's exit folded to "I'll bear down tonight on the
  necessary changes. Even the painful ones." (`meta-triage-colors.md`).
- **vol1 C8 (2026-12-11 run) — multi-day chapters under one date line:** {{Dear}}'s
  six-day seam now shows its own date line, *Friday, September 25* (author ruling
  2026-12-13): three cold readers (sol, glm, sonnet) recalculated there. The next-day
  turns ({{How It's Done}}, {{Fed}}, {{Sorority}}) stay quiet under the 2026-10-25
  ruling: the prose names the day itself, and no reader stumbled. {{The Bench}} is one
  continuous night.
- **vol1 C9 (2026-11-29 consensus) — date and place slips:** {{Substitution}} "the day
  they'd met," cut (they met on the lawn); {{Sorority}} "Thursday" → "Tuesday" (the
  induction). {{Famished}} "Three days away" stands: Vee counts the days she lives
  through.
- **vol1 C6 (2026-11-29 consensus) — Pace's competences at twenty-two; he never
  misreads Vee:** designed (author ruling 2026-11-29). The standard is plausible, not
  probable, and the book is built from composites of real people and situations.
  **Time:** on his own since fifteen, Pace had none of what fills a teenager's hours: no
  team sports (three sports with two-a-days come to roughly 1,000 hours a year), no
  academic extracurriculars, no family life, no video games or social media (about
  three hours a day for a typical teenager, some 1,100 hours a year; established
  obliquely at `two-towels.md:39` and `all-the-time.md:89`). From fifteen to twenty-two
  that is around 10,000 hours, several working years. His academic work doesn't tax
  him; powerlifting is about an hour four days a week; cycling is a two-season sport. A
  gifted boy alone in a house, with a patent's money, spends those hours learning to
  cook, build and sew. **Precedent:** the author has known excellent cooks, a first
  patent filed before eighteen, strong woodworkers and strong sewists, all young, and
  three of these skills in one person; and a man who began a master's in mathematics at
  sixteen, younger than Pace's eighteen. This is more plausible than the genre's
  billionaire boyfriend or kidnap-victim-turned-mafia-bride. **Why he looks perfect:**
  Vee is discovering him, and she idealizes him as she idealizes Randi. The reader
  measures her idealizations of Randi through Pace's POV (he knows Randi is from
  Kentucky; Vee hears the accent as Swiss). Her idealizations of Pace are measured by
  his own POV, alone or with Randi (he eats alone after Randi leaves,
  `swim-lanes.md:65`), and by clues on the page for a reread: the worn cookbooks, the
  plain well-used kitchen, the tools, the shirt with no label, the scar she takes for a
  birthmark. Randi's POV never shows Pace, by design. {{Rock}} is meant to land as a
  surprise. His small failings with Vee (the irritation at her mess in the bathroom)
  can only land in Volume 2, and the rupture is in Volume 2's last third. The camera is
  never his while Vee is present (`meta-craft-pace.md:31`). Character facts:
  `meta-arch-pace.md`, *Time and competence*.
- **vol1 C7 (2026-11-29 consensus) — Vee held back until chapter 3–4:** designed
  (author ruling 2026-11-29). The opening introduces the architects first: {{The
  Bench}} and {{Standards}} motivate Randi's psychology, {{The Pointing Game}} shows
  Pace's overconfidence, and {{See You Later}} gives Vee's interior. Capture readers take
  the wait as pull: 48 gates across chapters 1–4 with no STOP, and none of the
  ALMOST-STOPPEDs concerns the order. Readers wait for her ("WAITING: To meet Vee"), and
  her arrival lands ("Watching the trap close from inside Vee's head is a completely
  different kind of thriller"). Muse's own question names the design: Vee is "chosen
  before she chooses."

**Run of 2026-12-11 (letters only: opus, sol, muse-wonder, gemini-4-neon; $5.15)**
- **The re-run results for the five that were waiting:** C7 heat sag, **landed** (the
  finding is gone). C10 Pace never uneasy, **gone** in that form (the residue is C5
  competence, ruled designed 11-29). C1 debrief stacks, **partly landed** (the remaining C1
  retellings are ruled designed 11-29). C8 Brooke, **persists**, answered by the 11-28
  ruling (the system, not a person); recurring without new evidence. C15 forged message,
  **registered** (the editors quote Made-Up); its in-between recall is now in {{Presence}},
  misfiled as costume talk (`meta-plan-forged-message-reveal.md`).
- **vol1 C6 (2026-12-11), What to Wear is a stall:** left standing (author ruling
  2026-12-13). Trimmed twice already (11-20, 11-29). The two ALMOST-STOPPEDs are one vendor
  (opus, sonnet), at CAPTURE 6 with NEXT 9, and both land on beats the author protects: the
  shirt told with pride, and Pace's routine in his voice. Every remaining retelling is a
  different version for this audience. It's a breather (see the standing standard).
- **Run of 2026-12-14 (full: fact memory, capture ch1–52, cold reads, letters; $38.01).**
  **vol1 C3, Kayla's Saturday hair appointment:** recorded, no change (author ruling
  2026-12-14). One editor (opus) quotes it; it surfaced once before (11-22) inside the
  ruled "friends vanish" finding and no reader in any lane has ever raised it. The
  cluster's "3 editors" counted neon and muse, who complain about ch12 recap, not the
  appointment. **vol1 C8, Brooke:** the institution is the intent (author ruling
  2026-12-14; see 11-28); third run in a row with no new evidence. **vol1 C5, the
  {{Rock}} fireside runs long (math, Ohio food):** chapter-level, not structural (author
  ruling 2026-12-16). One passage in one chapter; all 14 capture lanes score {{Rock}} 7–10.
  It belongs to the chapter's triage, which keeps the math riff (`meta-triage-rock.md:135`)
  and holds the Ohio-food stretch as an open singleton (`meta-triage-rock.md:245`).
- **vol1 C7 (2026-12-11), slips:** the Ohio flight stands (`the-induction.md:33`): from
  parts of Ohio it's a ten-hour drive, and the flight's cost is about class and how Vee grew
  up. The Bench's "chapter dinner" on a Friday is now "the sisterhood thing"
  (`the-bench.md:25`): Randi leaves a house obligation for Pace in ch1, and Standards checks
  her excuse. Portion's "Friday to Sunday… every weekend" is Randi's jealous exaggeration,
  left standing. Sheri's "four seconds of her at the bar" fits with her watching
  afterwards, left standing.

## Volume 2

Run 2026-11-29: `vol2/` (Vol 2 alone, 12 shared findings) and `vol1-2/` (Vols 1–2,
Vol 2 judged, 9 shared findings); editors claude-opus-5-5, gpt-5.6-sol, muse-wonder,
gemini-4-neon.

- **vol2 C10 — the shirt washed twice:** slip, fixed (author ruling 2026-11-29). She
  washes it in {{Lesson}}; {{The New Ordinary}} is where she asks him to put the smell
  back (`new-ordinary.md:71`).
- **vol2 C7 / vol1-2 C7 — the bartender retell:** designed, made more of a tell. Two
  girlfriends, both given to hyperbole, telling a heartbreak dramatically
  (`broken-in.md:77`; `meta-triage-broken-in.md`).
- **vol2 C7 / vol1-2 C7 — "She cried":** designed. Randi is lying to Pace
  (`meta-note-space.md`).
- **vol2 C11 / vol1-2 C3 — {{The Outlier}} undated opening:** fixed; panel one is Mon
  Nov 2 (stats is 11 MWF). The Sunday-sleep and class-hour items are not slips. The
  group project stays a container.
- **vol2 C8 — Pace hears at the Rusty Nail, not at Chili's:** canon clarified, no prose
  change. Cacophony, not volume: one band is a single stream; screens, overhead music
  and every booth talking is not (`meta-arch-pace.md`, The Acoustic Deficit).
- **vol1-2 C5 — Sheri's timeline:** fixed. The outing moves to Sat Oct 17, before the
  {{Lesson}} fight; `the-usual.md:91` names Randi by Sheri's own October phrase, and
  Sheri does not praise Randi.
- **vol2 C9 / vol1-2 C8 — the New Year's chapters:** designed; kept. The author loves
  the whipsaw into Randi not knowing what happened with Vee, then the triptych; capture
  readers score them highly. Prior rulings are open to reconsideration, but the bar is
  high.
- **Already ruled, recorded:** the cut-off declaration (vol2 C1, vol1-2 C1); Daphne
  arriving late (vol2 C2, vol1-2 C4); Cassie passive (vol2 C4, vol1-2 C9); the cold-tap
  staircase (vol2 C5); Randi's multiple motives (vol2 C6); the cruiser (vol2 C12); the
  forged text deferred to the {{Gesso}} reveal (vol1-2 C6).
- **vol2 C3 — the mid-volume plateau:** acted on. {{Kernel}} (Mon Nov 16) breaks the
  domestic run with the floor world; {{Forward and Backward}} (Mon Oct 26) adds a fight.
  Whether the plateau is resolved is for the next structural pass to show.
- **vol1-2 C2 — the confession repeat:** acted on. {{The Practice Room}} now ends on
  Randi's note instead of a second goodbye.
- **Cassie passive (vol2 C4 / D9, vol1-2 C9), addendum:** passive is not a pushover
  (author 2026-12-10). {{Forward and Backward}} gives her one consequential challenge,
  the sorority fight, as D9 asked; the passivity ruling otherwise stands.
- **vol2 C4 (B9, D5) — MIRA changes nothing later:** designed and landing; editor-prior
  (author ruling 2026-12-10). The discovery shapes Vee's silence and her New Year's text
  and is held knowingly at `old-acquaintances.md:21–23` ("she knew whose money it was. And
  she envied the mountains anyway"); "eating her revulsion" (`fairytale.md:7`) carries
  Randi's side without opening her interior. Four capture readers (glm, opus, argon, ergo)
  and one cold read (kimi) make the link. The fuse is long by design. The rest of C4:
  Cassie is answered by {{Forward and Backward}}; the layoff is never grown into a wound
  (`meta-arch-cassie.md:12`); the project stays a container (vol2 C11).
- **vol1-2 C2 (A3, B5, D3) — the naming question starts late:** designed; editor-prior
  (author ruling 2026-12-10). Seeded by resonance in {{Lesson}} (`lesson.md:155`, :163)
  and at the pool in {{Not in Your Bed}} (`not-in-your-bed.md:129–161`); the label first
  snags in her at `kernel.md:63–65` ({{Kernel}}, written after the 2026-11-29 run); the
  question builds after Thanksgiving, with actions-for-words running sweet before it
  becomes the rub. No capture ALMOST-STOPPED in ch27–40 concerns it. Vee does not put the
  question to herself; pressing it earlier would spend the build.

**Run of 2026-12-11 (letters only)**
- **vol2 C1 / vol1-2 C2, the middle sag (4 of 4 editors):** acted on, not ruled away. The
  editors are right about repetition, which they can see and capture readers can't.
  Actions (author 2026-12-11/13): the food pass ({{Above Him}} and {{The New Ordinary}}
  recipes cut; "eating with the sound off" moved to Randi in {{All the Time}}, ahead of
  Vee's crackers line); {{Presence}} (ch37, Pace POV), which breaks the run with dramatic
  irony rather than friction between the couple, so the couple stays lovely for the
  breakup. {{Forward and Backward}} registered with the editors (zero drag). {{Kernel}} did
  not (drag 3/3, no editor quoted the "boyfriend" snag); it's a breather by capture, and its
  "boyfriend" beat is to be sharpened.
- **The triptych ({{Fairytale}}, {{Old Acquaintances}}, {{The Usual}}) stays:** one editor
  (sol) calls it long; two name it the volume's best architecture; capture is flat to
  positive with no ALMOST-STOPPED. A momentum claim the readers don't share. Once the middle
  is quicker, its slowness reads as contrast.
- **The bench's position:** against the wall right of the bedroom door, halfway to the
  bed, pulled out only for use (`meta-plan-pace-house.md`). `space.md:65` was right;
  {{The New Ordinary}} and {{Presence}} are fixed.
- **vol2 C8, slips:** "across town" is now "twenty minutes away" (`bare.md:49`); Boston is
  "his seminar" (`not-in-your-bed.md:9`; Pace away ~Nov 2–5).
- **vol2 C4 / vol1-2 C4, The Outlier's Nov 2 opening:** left standing. The editors follow
  the back-step and none is confused; the 11-29 dating stands.
- **Different-book, recorded once:** vol2 C10, Fairytale's breakfast in summary (the
  "eating her revulsion" paragraph, ruled 12-10); vol2 C11 / vol1-2 C8, the hook in ch50
  (the volume satisfies and hooks, per the standing standard); vol1-2 C10, wanting Vee to
  "form and reject" a thought about Randi (breaks the attraction rule: readers see it, Vee
  doesn't acknowledge it, `meta-note-vee-attraction-thread.md:48`).

**Run of 2026-12-14 (Volume 2 and Vols 1–2), rulings and actions (author 2026-12-14/16)**
- **vol2 C2 / vol1-2 C2–C3, the confession formula:** designed. Vee and Randi talking
  about sex over lunch is the idea the book was built around. {{The Practice Room}} was
  varied substantially and the finding did not move, so satisfying it would mean cutting
  chapters or adding plot. The chapters carry the want, for the erotica and for
  characterization. **Protected:** {{All the Time}} (reworked, now among the best
  chapters), {{Four}} (essential; revelatory, not static), {{One Bite}} (tension
  throughout and a stinger at the end). **{{Space}}: kept.**
- **The stall (ch40–46):** acted on. The low run was the Cassie and floor chapters; the
  readers missed Randi, offstage Nov 16–Dec 31. {{Dancer}} (Sat Dec 5) renders the last
  Saturday; {{Cluster}} (Mon Nov 2) puts Randi back earlier.
- **Cassie truce / The Outlier's back-step and trio:** acted on. The {{We Find Out}} wings
  opener is the reconciliation, in reading order; {{The Outlier}}'s panel one is now
  {{Cluster}}, with Cassie's one unheeded sentence. The diptych is knowingly given up.
- **Daphne arriving late:** a seed in {{Four}} (`four.md:311`), image of the lie only,
  in Pace's interior.
- **vol2 C1, "presents this as full satisfaction":** answered from inside the book. Vee's
  own decision in {{My Friend Randi}} ("I want him back more than anything"), held at the
  door in {{Nothing Underneath}}, and "now she had him." {{Believe Me}} re-dated to Fri
  Dec 18 so the walkout leaves her completely alone.
- **Vee never questions the kisses:** a narrow exception to the Volume Two kiss rule,
  used twice ({{Dancer}}, the thought broken off; {{My Friend Randi}}, explained away),
  never about wanting Randi and never answered (`meta-plan-satc-tracks.md:110`).
- **vol1-2 C5, Randi's withdrawal from Pace happens off the page:** designed (author
  2026-12-16). Randi's interior stays closed. The withdrawal shows from outside: the
  "hormones" in {{Four}}, and "Men suck," she agreed in {{Dancer}}, sounding "like
  somebody had made her cry." She and Pace don't meet again until {{Among Friends}}, and
  Pace thinks about it in {{The Usual}}.

**Run of 2026-12-17 (Volume 2 and Vols 1–2; letters, consensus, reconcile)**
- **vol1-2 C4 — Pace explains away the tampering:** acted on (author 2026-12-17). Pace's blindness is willful: if he thinks too hard he will see that what he wants hurts someone he cares about, so he doesn't do the thinking. {{Four}}'s drawer (`four.md:329`) now has him start the thought and refuse it before the house-settling explanation; {{Presence}} unchanged (`meta-triage-four.md`, "The drawer: willful blindness").
- **vol2 C1/C11, vol1-2 C1 — the middle cycle:** designed; different-book (author 2026-12-17). The volume is built as contemplative waves of pleasure, wanting, sex and food; the togetherness draws Vee out, and the lushness echoes Vee herself. The 12-11 food pass trimmed the long cooking and the finding did not move: what the editors name is the form, and answering it would mean rewriting a dozen chapters and their echoes. Capture shows no stall in ch33–44 (no standing ALMOST-STOPPED, drag ≤1/4). Supersedes the 12-11 "acted on, not ruled away" for the shape; individual over-long beats are still fair game when readers flag them. Do not reopen on editor repetition alone.
- **Already ruled, recorded (2026-12-17 run):** confession formula (vol2 C2); the project after MIRA (vol2 C3, vol1-2 C3); the dress text, deferred to the reveal after {{Gesso}} (vol2 C4); Randi's off-page withdrawal (vol2 C5, vol1-2 C6); the naming question starts late (vol2 C6, vol1-2 C2); the unfinished "I l—" (vol2 C7, vol1-2 C5; `meta-triage-nothing-underneath.md`); Cassie thins late (vol2 C8, vol1-2 C7); Vee's denial of Randi, read by sonnet and kimi as self-protection (vol2 C9; the kiss exception); the bar retellings (vol2 C10; the bartender retell and "She cried").
- **Gone since the 12-14 run:** the decision not shown as a real choice (12-14 vol2 C1, vol1-2 C1); Daphne late (vol2 C3); the Cassie rift (vol2 C6); ch48–50 (vol2 C7); the Nov 2 back-jump (vol2 C8, vol1-2 C4); no awareness of the ch51 kiss (vol1-2 C6).
- **Trial editor:** ergo-1.0 letters for vol2 and vol1-2, kept out of the consensus (`vol2/trial/`, `vol1-2/trial/`). It credits Vee's choice and independently raised the middle cycle and Cassie; missed the tampering and the dress text.
