# Trigger log

Running inventory of dated, unmeasured claims. Scouting works on inventory — ideas come
from having 40 of these to cross against each other, not from thinking hard on demand.

**The filter:** keep only claims asserted *without* a measurement. If it arrives with a
benchmark table, it's already measured — go read it instead of logging it.

**Quote verbatim.** Paraphrasing destroys the signal, because the signal is precisely how
unhedged the original sentence was.

Review weekly. Prune anything older than ~4 months that nobody picked up — either the gap
closed or it wasn't interesting.

---

| Date | Source | Verbatim claim | Unmeasured because | Candidate axes | Status |
|---|---|---|---|---|---|
| 2026-11-20 | *(example)* vendor release notes | "Swapping models in and out of GPU memory is expensive." | Asserted everywhere, no published numbers at any model size | model size × dollars × PCIe vs NVLink | crossed → brief drafted |
| 2026-11-14 | *(example)* engine GitHub issue #12345 | "cache restored wrong state in a smoke test, for a reason we did not find" | Nobody characterised the failure or its frequency | integrity gap (not a crossing) — see gap-finding.md §6 | **high value, free** |
| | | | | | |

**Status values:** `new` · `filtered out (<why>)` · `crossed` · `scoop-searched` ·
`brief drafted` · `killed by Exp01` · `taken by <who>`

---

## Weekly sweep checklist

Half an hour, same slot each week. The discipline matters more than the thoroughness.

- [ ] Vendor engineering blogs for the stacks I work on
- [ ] Release notes / changelogs for the engines I use
- [ ] Open issues and RFCs on those engines — including recently *closed* ones
- [ ] New open-weight or open-code releases and their launch posts
- [ ] Pricing / billing doc changes (a new billing dimension is a new cost axis)
- [ ] Essays or threads that got unusual traction this week
- [ ] Anyone's public research topic list — note the owner label, don't take live topics

## Found an integrity note?

An unexplained wrongness note in someone's repo or issue tracker ("restored wrong state",
"for a reason we did not find", "disabled pending investigation") is the highest-value
trigger kind. Flag it immediately and in bold. Correctness bugs get cited *and* fixed, the
first experiment is often CPU-only and under $20, they reach main-track systems venues, and
almost nobody is racing you for them.
