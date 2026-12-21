#!/usr/bin/env python3
"""How big, and what kind, is a prose change a reader has not seen? (author 2026-12-20)

Every gate and cold read records `prose-sha`, the hash of the chapter it read. A hash
says only "changed". This module says how much and what kind:

  size   found automatically: the version the reader read is located in git (the
         commit whose cleaned chapter text has that hash), then diffed word by word
         against the current text — words changed, sentences added/removed, share of
         the chapter.
  kind   declared by the author, as a commit-message trailer on the commit that made
         the edit (one line per kind; an optional (slug, slug) limits it):

           Prose-Scope: cosmetic — Wed not Thu; hair to her shoulder blades
           Prose-Scope: plant (water-wings) — one sentence, Pace looks young
           Prose-Scope: revision (water-wings) — coda rewritten

         cosmetic  the read is unchanged in substance: stale reads count as current.
         local     the chapter reads differently, by a cut or a swap (a gloss cut, a line
                   moved, a food beat recast), but nothing downstream leans on it: the
                   chapter's own reads are stale; downstream reads and fact checkpoints
                   stay current (author 2026-12-20).
         echo      a small addition for the reader's ear, not the fact record (a motif
                   seed whose payoff states its own point): like a plant for reads
                   (own reads current; downstream gates flagged, up to its payoff if it
                   names one), but fact checkpoints stay current (author 2026-12-20).
         plant     a small addition later chapters may lean on: the chapter's own read
                   counts as current, but downstream reads and fact checkpoints are
                   flagged as possibly missing it. A plant may name its payoff chapter,
                   `plant (water-wings→rock)` (or `->`; toml `until = "rock"`): it matters
                   only to what is read before the payoff, since after it the reveal is
                   on the page (author 2026-12-20). Checkpoint ck-ch<B> needs it only if
                   B is before the payoff; a gate at chapter N only if N <= the payoff.
         revision  re-read.
         Commits already made can be labelled after the fact in audits/prose-scope.toml:
           [[label]]
           commit = "1dc16739"      # prefix ok
           slugs = ["water-wings"]  # optional
           scope = "plant"
           until = "rock"           # optional: the payoff chapter
           note = "TA age seed"

A range of edits takes its most serious label (cosmetic < local < echo < plant < revision); any
unlabelled commit, or an uncommitted change, makes it "unlabelled", which the reports
treat as today's plain "stale". A "cosmetic" label whose diff is not small (a sentence
added or removed, or more than COSMETIC_MAX_PCT of the chapter) is reported as a
mismatch and treated as unlabelled.

  tools/prose_scope.py --slug water-wings --sha 0dcf24d08837     # one read
  tools/prose_scope.py --slug water-wings --since 1dc16739         # since a commit
"""
from __future__ import annotations

import argparse
import difflib
import functools
import hashlib
import re
import subprocess
import sys
import tomllib
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import checkpoint_bundle  # noqa: E402

RANK = {"cosmetic": 0, "local": 1, "echo": 2, "plant": 3, "revision": 4, "unlabelled": 5}
COSMETIC_MAX_PCT = 2.0
TRAILER_RE = re.compile(
    r"^Prose-Scope:\s*(cosmetic|local|echo|plant|revision)\s*(?:\(([^)]*)\))?\s*(?:[—–-]+\s*(.*))?$",
    re.I | re.M)
SENT_RE = re.compile(r"(?<=[.!?…])[\"”’*_)]*\s+")


def git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True,
                          check=False).stdout


def sha(clean: str) -> str:
    return hashlib.sha256(clean.encode()).hexdigest()[:12]


def clean_at(slug: str, commit: str | None) -> str | None:
    """Cleaned chapter text at a commit (None = working tree); None if absent."""
    if commit is None:
        return checkpoint_bundle.clean_scene_text(slug)
    raw = git("show", f"{commit}:scenes/{slug}.md")
    if not raw:
        return None
    try:
        return checkpoint_bundle.clean_scene_text(slug, raw)
    except RuntimeError:
        return None


@functools.lru_cache(maxsize=None)
def history(slug: str) -> tuple[str, ...]:
    """Commits touching the chapter, newest first."""
    return tuple(git("log", "--format=%H", "--", f"scenes/{slug}.md").split())


@functools.lru_cache(maxsize=None)
def find_read_commit(slug: str, read_sha: str) -> str | None:
    """The newest commit whose cleaned chapter hashes to `read_sha` (a reader read the
    text as of that commit, or of uncommitted text identical to it)."""
    for c in history(slug):
        t = clean_at(slug, c)
        if t is not None and sha(t) == read_sha:
            return c
    return None


def diff_stats(old: str, new: str) -> dict:
    ow, nw = old.split(), new.split()
    changed = 0
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, ow, nw, autojunk=False).get_opcodes():
        if op != "equal":
            changed += max(i2 - i1, j2 - j1)
    os_ = {s.strip() for s in SENT_RE.split(old) if s.strip()}
    ns_ = {s.strip() for s in SENT_RE.split(new) if s.strip()}
    # a sentence counts as added/removed only if nothing close to it survives
    def unmatched(a, b):
        return [s for s in a - b
                if not difflib.get_close_matches(s, list(b - a), n=1, cutoff=0.6)]
    return {"words_changed": changed, "words": len(nw), "words_before": len(ow),
            "pct": 100.0 * changed / max(1, len(ow)),
            "sent_added": len(unmatched(ns_, os_)),
            "sent_removed": len(unmatched(os_, ns_))}


@functools.lru_cache(maxsize=None)
def retro_labels() -> tuple[dict, ...]:
    p = REPO / "audits" / "prose-scope.toml"
    if not p.exists():
        return ()
    return tuple(tomllib.loads(p.read_text()).get("label", []))


PAYOFF_RE = re.compile(r"\s*(?:→|->)\s*")


def commit_labels(commit: str, slug: str) -> list[tuple[str, str, str | None]]:
    """[(scope, note, until)] a commit declares for this chapter; `until` is a plant's
    payoff slug, or None."""
    out = []
    for m in TRAILER_RE.finditer(git("log", "-1", "--format=%B", commit)):
        scope, slugs, note = m.group(1).lower(), m.group(2), (m.group(3) or "").strip()
        until = None
        if slugs:
            items = [PAYOFF_RE.split(s.strip(), maxsplit=1) for s in slugs.split(",")]
            hit = [it for it in items if it[0] == slug]
            if not hit:
                continue
            until = hit[0][1].strip() if len(hit[0]) > 1 else None
        out.append((scope, note, until))
    for lab in retro_labels():
        if commit.startswith(str(lab.get("commit", "~"))) and (
                not lab.get("slugs") or slug in lab["slugs"]):
            out.append((str(lab["scope"]).lower(), str(lab.get("note", "")),
                        lab.get("until")))
    return out


def assess_since(slug: str, since: str | None) -> dict:
    """Size and kind of every change to `slug` after commit `since` (exclusive),
    including uncommitted edits. since=None means the version is unknown."""
    cur = clean_at(slug, None)
    if since is None:
        return {"slug": slug, "known": False, "scope": "unlabelled", "labels": [],
                "stats": None, "mismatch": False}
    old = clean_at(slug, since) or ""
    stats = diff_stats(old, cur)
    labels, scope = [], "cosmetic"
    commits = git("log", "--format=%H", f"{since}..HEAD", "--", f"scenes/{slug}.md").split()
    for c in commits:
        if clean_at(slug, c) == clean_at(slug, f"{c}~1"):
            continue  # touched the file but not the prose a reader sees
        labs = commit_labels(c, slug)
        if not labs:
            labels.append((c[:8], "unlabelled", "", None))
            scope = "unlabelled"
            continue
        for sc, note, until in labs:
            labels.append((c[:8], sc, note, until))
            if RANK[sc] > RANK[scope]:
                scope = sc
    head = clean_at(slug, "HEAD")
    if head is not None and head != cur:
        labels.append(("worktree", "unlabelled", "uncommitted edit", None))
        scope = "unlabelled"
    if not commits and head == cur and old == cur:
        scope = "cosmetic"  # nothing a reader would see
    mismatch = (scope == "cosmetic" and
                (stats["sent_added"] or stats["sent_removed"] or stats["pct"] > COSMETIC_MAX_PCT))
    if mismatch:
        scope = "unlabelled"
    return {"slug": slug, "known": True, "since": since[:8], "scope": scope,
            "labels": labels, "stats": stats, "mismatch": mismatch}


@functools.lru_cache(maxsize=None)
def assess_read(slug: str, read_sha: str) -> dict:
    """Assess what changed since the version a reader read (by its prose-sha)."""
    return assess_since(slug, find_read_commit(slug, read_sha))


def changed_since_file(slugs: list[str], path: Path) -> list[dict]:
    """For a derived artifact (a fact checkpoint): which of `slugs` changed after the
    commit that last wrote `path`, each assessed. [] if none or path is untracked."""
    since = git("log", "-1", "--format=%H", "--", str(path.relative_to(REPO))).strip()
    if not since:
        return []
    out = []
    for slug in slugs:
        old = clean_at(slug, since)
        if old is None:
            # a chapter inserted after the artifact was written: it has never seen it
            out.append({"slug": slug, "known": False, "scope": "unlabelled", "labels": [],
                        "stats": None, "mismatch": False, "new": True})
        elif old != clean_at(slug, None):
            out.append(assess_since(slug, since))
    return out


@functools.lru_cache(maxsize=None)
def position(slug: str) -> int | None:
    """1-based reader-sequence number of a chapter (None if not in the sequence)."""
    s = checkpoint_bundle.reader_slugs()
    return s.index(slug) + 1 if slug in s else None


def scope_for(a: dict, n: int, facts: bool = False) -> str:
    """The chapter's scope as it bears on something read at chapter position n (a gate at
    N, or a checkpoint through B with n = B + 1): plant labels whose payoff comes before n
    are spent and drop out; with facts=True, echo labels drop out too. Mismatched or
    unknown assessments stay as they are."""
    if not a.get("known") or a.get("mismatch"):
        return a["scope"]
    worst = "cosmetic"
    for _c, sc, _note, until in a["labels"]:
        if sc in ("plant", "echo") and until and (position(until) or 10**6) < n:
            continue
        if facts and sc == "echo":
            continue
        if RANK[sc] > RANK[worst]:
            worst = sc
    return worst


def own_read_current(a: dict) -> bool:
    """A read of the changed chapter itself still stands."""
    return a["scope"] in ("cosmetic", "echo", "plant")


def affects_after(a: dict, n: int) -> bool:
    """The change can matter to a gate at chapter n downstream of it."""
    return scope_for(a, n) not in ("cosmetic", "local")


def affects_facts(a: dict, b: int) -> bool:
    """The change can matter to fact checkpoint ck-ch<b>, which is read from b + 1 on.
    A plant counts until its payoff: ck-ch<b> needs it only if the payoff is after b."""
    return scope_for(a, b + 1, facts=True) not in ("cosmetic", "local")


def summarize(assessments: list[dict]) -> str:
    """One line: the worst scope and the chapters by scope."""
    if not assessments:
        return "no chapter text changed since it was written"
    by = {}
    for a in assessments:
        by.setdefault(a["scope"], []).append(a["slug"])
    worst = max(by, key=lambda k: RANK[k])
    parts = [f"{k}: {', '.join(v)}" for k, v in sorted(by.items(), key=lambda kv: RANK[kv[0]])]
    return f"worst {worst} — " + "; ".join(parts)


def describe(a: dict) -> str:
    if a.get("new"):
        return "chapter added since — unlabelled"
    if not a["known"]:
        return "read version not found in git — unlabelled"
    s = a["stats"]
    size = (f"{s['words_changed']} words changed ({s['pct']:.1f}%)"
            + (f", +{s['sent_added']} sentence(s)" if s["sent_added"] else "")
            + (f", −{s['sent_removed']} sentence(s)" if s["sent_removed"] else ""))
    labs = "; ".join(f"{c} {sc}" + (f"→{until}" if until else "") + (f" — {note}" if note else "")
                     for c, sc, note, until in a["labels"]) or "no prose commits"
    flag = "  [label says cosmetic, diff is not small]" if a["mismatch"] else ""
    return f"{size} · {a['scope']} · {labs}{flag}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--slug", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--sha", help="a gate's or review's recorded prose-sha")
    g.add_argument("--since", help="a commit")
    a = ap.parse_args()
    r = assess_read(a.slug, a.sha) if a.sha else assess_since(a.slug, a.since)
    print(f"{a.slug}: {describe(r)}")


if __name__ == "__main__":
    main()
