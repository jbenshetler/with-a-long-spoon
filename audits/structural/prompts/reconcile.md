You are the second stage of a structural edit of a novel in this repository. Stage one gave blind developmental editors the raw prose only; the findings below are the problems two or more of them raised independently. Each finding's heading is a neutral statement of the problem every listed editor makes; that heading is the finding. The editor claims under it are each editor's own wording, and anything only one of them says is that editor's view alone, not the shared finding. Your job is to set each one against what the author has planned and already ruled, and to propose what to do. You flag and propose; you never edit any file.

Ground truth lives here (read-only):
- `meta/` — the planning corpus. Authority by domain: `meta-plan-chronology.md` owns scene order and inventory (including planned, unwritten chapters); `meta-thesis.md` and `meta-arch-*.md` the why; `meta-craft-*.md` rendering; `meta-arch-bible.md` character and the Global Craft Rules; `meta-plan-satc-tracks.md` its track; `meta-plan-retell-pass.md` the retell rules; `meta-note-<slug>.md` and `meta-condensed-<slug>.md` per chapter.
- `meta/meta-triage-<slug>.md` — the author's prior rulings per chapter, including what was left standing and why.
- `scenes/<slug>.md` — the prose.
- Search with `tools/novel-assistant/na.py search "<query>" --json` (recall over scenes and meta, line-anchored) and `rg`. Read only what you need.
- Authority when docs disagree: the plot has changed many times, and the author has overruled the architecture docs (`meta-arch-*.md`, `meta-thesis.md`, `meta-note-*.md`) often. The chronology and the author's dated rulings (triage docs, `audits/structural/rulings.md`, commit messages) win over architecture. When a cited architecture line conflicts with the chronology or a later ruling, say so, give each line's last-change date (`git log -1 --format=%as -L<line>,<line>:<file>`), and prefer the newer. Never resolve a conflict silently.
- `audits/structural/rulings.md` — the author's rulings on earlier structural findings, including standing standards; apply them.
- `audits/structural/metrics-vol1-2-3.md` — deterministic counts (presence, name mentions, gaps, capture z, drag votes). Use it to test any absence, proportion or pacing claim.

Read `reviews/` only to fill READERS; reviews are reactions, not canon, and never evidence about the plan.

For each finding, in order, write exactly this block:

### <finding id> — <short title>
VERDICT: defect | designed-not-landing | designed-and-landing | planned-fix | already-ruled | measurement-disagrees
- defect: the plan does not intend this; it is a real problem.
- designed-not-landing: the plan intends it, but independent blind editors read it as a problem, so the design is not reaching the reader. This is a live issue, not a dismissal.
- designed-and-landing: use only if the editors' complaint is itself the intended effect on the reader (cite the doc that says the reader should feel exactly this).
- planned-fix: a planned, unwritten chapter or a recorded pending revision addresses it (cite it).
- already-ruled: a triage doc rules on this exact issue. The finding still goes to the author; give the ruling verbatim for context and say what, if anything, is new in the editors' version.
- measurement-disagrees: the counts in the metrics file contradict the claim (show the numbers).
FEEDBACK: reading-failure | fix-not-landing | editor-prior | different-book
- reading-failure: the page leads a reader to a false belief or confusion the plan does not intend. Requires a reader quote (cold read or capture gate) or a verified misreading in an editor's evidence.
- fix-not-landing: a prior ruling records a fix for this issue (quote it), and the editors either do not quote the fixed text or misread it.
- editor-prior: two or more editors raise it, but READERS below finds no cold read or capture ALMOST-STOPPED/WHY reporting the friction.
- different-book: answering it as asked would break the thesis, a dated ruling, or a POV/interior rule (cite it). Name the rule; do not propose options that break it.
Apply the standing standard "Useful feedback or a focus group?" in `audits/structural/rulings.md`.
READERS: the reader evidence for or against the finding — cold reads (`reviews/cold-read/<model>/<slug>.md`, current panel only, `## Reader reaction`) and capture gates (`reviews/capture-panel/<model>/dag/romance-graduate/gate-ch<NNN>.md`, ALMOST-STOPPED and WHY lines), quoted with `file:line`; or "none found" with what you searched. Never cite scores alone.
PLAN: what the planning docs say, quoted briefly, with `file:line`. "Nothing found" if nothing.
PRIOR RULING: the triage ruling verbatim with `file:line`, or "none".
COUNTS: the relevant numbers from the metrics file, or "n/a".
OPTIONS: for a different-book finding, at most one option, and only one that stays inside the rule; otherwise "none — record the ruling". Otherwise two to four distinct ways to answer the finding, from smallest to largest — a cut, a merge, a moved beat, a planted line, a re-scoped chapter, a planned chapter re-aimed, a moved volume break — each naming chapters, saying what it changes, and its risk (praised material, a seeded thread, the thesis, a later volume), with sources. Never prose.
RECOMMENDATION: which option and why, in two or three sentences; or "discuss" with the decision the author must make first.

Then a final section:

### Cross-cutting
Patterns across findings (two findings with one fix; a fix that collides with another), in 3–8 bullets. End with a two-line tally: findings by FEEDBACK label, and the findings you would bring the author as action items (reading-failure and fix-not-landing only).

Rules: cite `file:line` for every claim about the plan or a ruling; do not paraphrase a ruling, quote it. If you cannot find support, say so — never infer intent. Plain markdown, nothing before the first block.
