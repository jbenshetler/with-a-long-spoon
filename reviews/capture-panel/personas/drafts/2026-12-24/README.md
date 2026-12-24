# Persona drafts, 2026-12-24: `poly-romance` (candidate, not promoted)

The Polyamory Romance shopper, for testing whether the book holds the Kindle Polyamory
Romance shelf. Era-2 method (`../2026-12-18/README.md`), with one change: the merges
ran on claude-sonnet-5-5 (subscription) instead of glm/deepseek (OpenRouter, paid), so
the whole run was free.

- `research.md`: web research on the segment, no book knowledge; informs the brief only.
- `poly-romance.txt`: the blind brief (shape of `../2026-12-18/graduate-bicurious.txt`).
  Items 3, 6 and 8 add the segment's tested limits: secrecy, a couple seeking a third,
  pairing balance, choose-one endings, series patience, a heroine's awakening to a woman.
- `poly-romance--{claude-opus-5-5,gpt-5.6-sol}.md` → `poly-romance--merged.md`
  (`persona-merge-prompt.txt`, `persona-merge-input.txt`).
- HOW YOU READ: `reading-item.txt` (copied from 2026-12-18) on both models →
  `poly-romance--read--merged.md` (`read-merge-prompt.txt`, `read-merge-input.txt`).
- `poly-romance--candidate.md`: persona + HOW YOU READ, for the author to edit before
  promotion to `../../poly-romance.md`. Over length (621 + 217 words vs. 350–450 +
  120–180 asked); the merge model ignored the limit.
