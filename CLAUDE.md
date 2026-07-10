# CLAUDE.md


----


Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.
---


## Commit, versioning & handoff convention (follow exactly)

### Sessions and steps
- `main` carries ONE commit per session: `floatN: <session headline>` (N increments once per session).
- Work each session on a branch named `floatN`, committing small self-contained STEPS
  `floatN.m: <change>` (m = 1, 2, 3…), each carrying before→after numbers where relevant.
  Commit steps FREQUENTLY so a crash/restart/compression loses no progress.

### Landing on main (squash-and-merge)
- Land via squash-merge. SET THE SQUASH TITLE EXPLICITLY to `floatN: <session headline>` —
  do NOT accept GitHub's prefill (it defaults to the branch/PR name, which is wrong). The
  headline summarizes the WHOLE SESSION's net outcome (before→after of the main goal/metric),
  not the last step. Keep the prefilled step-message list in the body.
- PRESERVE STEP HISTORY: squashing drops the per-step commits from `main`. Before deleting the
  session branch, tag its tip (`floatN-steps`) and push the tag — or just keep the branch. That
  tag/branch is the only durable record of the step-by-step diffs.
- In committed docs, reference step numbers (`floatN.m`), branch, or tag names — NOT raw commit
  hashes (squash/rebase invalidates hashes).

### main mirroring
- Keep local `main` a mirror of the remote: sync with `git pull --ff-only` (fast-forwards a
  lagging `main`; refuses if `main` diverged — a divergence means something landed on `main`
  that shouldn't have; investigate, don't force). After any squash-merge, `git rev-parse main`
  must equal `git rev-parse origin/main`.

### Reproducibility (per landed commit)
- Maintain `REBUILD.md` at repo root: how to rebuild non-git artifacts (data, caches, derived
  outputs); required credentials/env/services and where each goes; pinned params (date ranges,
  seeds, configs); how to verify a rebuild matches; non-determinism caveats.
- `.gitignore` must exclude bulk data / binary caches, credentials & secrets, build artifacts,
  logs. NEVER commit secrets (`sapi.txt`/`mapi.txt`/`dbapi.txt`), `data/`, `*.jsonl`, or files
  over the size limit (10 MB). Leave human-maintained version files (`version.txt`) alone.
- Pin dependency versions (`requirements.txt`/`pyproject.toml`/`package.json` + lockfiles).

### Handoff (source of truth across sessions)
- Maintain the handoff doc (`FLOAT_HANDOFF_*.md`) with two sections:
  - **§Durable Knowledge** — cumulative load-bearing facts. Append/merge; NEVER wipe. Mark a
    fact `superseded by … (reason)` or correct one proven wrong (say why) — never silently drop.
  - **§Current state / in-progress** — a snapshot of "now"; rewrite each update.
- Commit handoff updates frequently.
- ON STARTUP / AFTER ANY CONTEXT COMPRESSION, before acting: re-read the latest `FLOAT_HANDOFF_*.md`
  (both sections). Conversation memory may be summarized lossily; the committed handoff + git
  history are the source of truth.
----



## TEMP INSTRUCTIONS

use only 12 agents at a time. make sure that it's work is interuption reselient, so if the llm is stopped by usage credits, it can pick up again later.  let me know if there are any concerns before you start.

## CURRENT GOALS (small-cap point-in-time float)

**Deliverable:** a point-in-time **free float** for **non-OTC US small-cap** stocks, for
**every trading day**, ultimately **~3 years** — built by the cost-effective §16 system
(recipe cache + event-driven recompute + holder registry + deterministic leg + thin LLM
tail: derive a recipe once, replay it free every day until an exclusion-changing filing
fires a re-derive). **Small-cap accuracy is the top priority** — small caps ARE the hard
tail (foreign/ADS, reverse splits, multi-class, micro-cap dilution).

**Benchmark:** score accuracy vs the **1,025 LLM-derived labels** (`float_is.csv`, ~95%
accurate vs DT, on the right dates) — NOT DT (DT = coarse single-date O/S cross-check only).

**Current state:** system built + audited (float24) + cold-path hardened (float25). HONEST
FRESH-RUN small-cap accuracy ≈ **65% within-10%** vs labels (cold AND warm — **warming is a COST
optimization, not accuracy**); **GATE(<20M) ≈ 96%**; by size 58% micro → 78% large. The prior
71% / 90–95% were optimistic dev-sample numbers. Real cost ≈ **$2–3K/yr** (~$7K/3yr backtest),
NOT $300–600. Biggest accuracy lever = **fuller dossiers** (62→~85% est, a cost trade); DT is
~90–95% self-consistent. Cache = float24 baseline (33 recipes; production NOT warmed). Full
detail: `STATUS.md` §11 "float25".

**Working discipline (load-bearing at 3yr / full-universe scale):** fix known bugs →
**validate on a stratified small-cap sample** → warm the cache **incrementally**
(versioned / append-only / resumable, QC checkpoint per batch) → only then scale. **Do NOT
run the full cache before validating** — a systematic bug baked into the full cache costs
far more to redo than the trivial validation sample; the cache is incremental, so scaling
never needs a monolithic redo.