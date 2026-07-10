#!/usr/bin/env python3
"""Recipe-O/S QC gate — catch a cached recipe whose os_M is WRONG before it corrupts every later
replay of that ticker. A recipe is the anchor every later day replays from, so a bad O/S (pre-split,
wrong class, misparse) is a silent, compounding error.

Hard fact (verified on SST/SPRC/CLRO): deterministic O/S sources are themselves often stale, so a
plain recipe-vs-XBRL disagreement CANNOT tell a correct override (foreign issuer using the current
cover count vs a stale annual XBRL) from a wrong O/S. So this gate is TWO tiers, and it NEVER
auto-edits — it only selects recipes to re-derive:

  ERROR  : a FRESH single-class XBRL (fact end within FRESH_D of the anchor) contradicts the recipe
           os_M by >2x. The XBRL is current, so the recipe is wrong (the CLRO 1.7-vs-26 failure).
  VERIFY : det_float flags an O/S-risk regime (+split / +staleos / +adsOS / +foreignos / +osdisagree)
           -> the O/S is NOT deterministically confirmable (stale XBRL across a split, foreign annual,
           XBRL/regex conflict). Re-derive with a second agent and compare (the SST 75M pre-split
           failure hides here; SPRC's correct foreign override also lands here -> a re-derive confirms it).

Usage:  python qc_recipes.py             # scan _recipes_emitted.json -> ERROR + VERIFY lists
        python qc_recipes.py --json err  # the ERROR [{t,a,cik}] list (re-derive first)
        python qc_recipes.py --json all  # ERROR + VERIFY list (full re-derive-and-compare set)
"""
import os, sys, json, datetime as _dt
import det_float as D

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRESH_D = 120          # an XBRL fact whose cover date is within this many days of the anchor is "fresh"
RISK_TOKENS = ("split", "staleos", "adsOS", "foreignos", "osdisagree")


def _agree(p, q, k=2.0):
    return bool(p) and bool(q) and (1.0 / k) <= (p / q) <= k


def qc_recipe(t, a, cik, rc):
    """Return (tier, reason): tier in {'', 'ERROR', 'VERIFY'}."""
    R = rc.get("os_M")
    if not R or not cik:
        return ("", "")
    ar = rc.get("ads_ratio", 1.0) or 1.0
    x = D.xbrl_os(cik, a) or {}
    g = D.regex_os(cik, a) or {}
    xv, nclass, end = x.get("val_M"), x.get("n_at_pick", 1) or 1, x.get("end")
    fresh = bool(end) and (_dt.date.fromisoformat(a) - _dt.date.fromisoformat(end)).days <= FRESH_D
    # ERROR: a fresh, single-class XBRL contradicts the recipe O/S (native or ADS-listed) by >2x
    if fresh and nclass <= 1 and xv and not (_agree(R, xv) or _agree(R / ar, xv)):
        return ("ERROR", f"fresh XBRL {xv:.3f} (end {end}) contradicts recipe os {R:.3f}")
    # VERIFY: det_float is in an O/S-risk regime it can't confirm deterministically
    risk = [tok for tok in RISK_TOKENS if tok in D.full(t, a, cik).get("conf", "")]
    if risk:
        return ("VERIFY", f"O/S not det-confirmable ({'+'.join(risk)}); recipe os {R:.3f}")
    return ("", "")


def main():
    emit = json.load(open(os.path.join(ROOT, "_recipes_emitted.json"), encoding="utf-8"))
    err, ver = [], []
    for e in emit:
        rc = e.get("recipe")
        if not rc:
            continue
        tier, reason = qc_recipe(e["t"], e["a"], e.get("cik"), rc)
        rec = {"t": e["t"], "a": e["a"], "cik": e.get("cik"), "reason": reason}
        (err if tier == "ERROR" else ver if tier == "VERIFY" else []).append(rec)
    if "--json" in sys.argv:
        which = sys.argv[sys.argv.index("--json") + 1] if len(sys.argv) > sys.argv.index("--json") + 1 else "err"
        out = err + (ver if which == "all" else [])
        print(json.dumps([{k: r[k] for k in ("t", "a", "cik")} for r in out]))
        return
    print(f"QC'd {len(emit)} recipes -> {len(err)} ERROR (re-derive now) | {len(ver)} VERIFY (re-derive-and-compare)\n")
    for label, lst in (("ERROR (fresh XBRL contradicts recipe O/S)", err),
                       ("VERIFY (O/S in a det-unconfirmable regime)", ver)):
        print(f"== {label}: {len(lst)} ==")
        for r in lst:
            print(f"  {r['t']:6} @ {r['a']}  — {r['reason']}")
        print()


if __name__ == "__main__":
    main()
