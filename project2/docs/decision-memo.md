# Decision Memo — Project 2

**Author:** Will Gao | gao713@purdue.edu
**Date:** November 17, 2026
**Course:** FIN 43900 — AI in Finance, Fall 2026

**AI tools used:** Antigravity (Claude) for code generation and debugging. Analysis, checks, and investment decisions are the author's.
**This is a course project, a learning demonstration, not investment advice.**

---

## Recommendation

**DEFER portfolio adoption** until the Meridian Foundation committee selects the pilot's optimization criterion and loss-limit response. The constrained inverse-volatility 60/40 allocation remains a benchmark-aligned mechanics probe. **REJECT** the high-yield OAS timing signal as a tactical overlay.

## The Mandate

The Meridian Foundation seeks CPI + 4% net of costs over rolling five-year periods. This project uses a four-asset-class teaching universe (GovBond, CorpBond, USEquity, IntlEquity) to study mechanics. The governing mandate also requires long-only investing, no borrowing/shorting/derivatives, a $3M daily-liquid government-securities reserve, 90% five-day liquidity, issuer concentration at or below 8%, annual turnover at or below 25% absent approval, and quarterly review.

### Scope Boundary

This application is decision support, not a trading system. It can compare the supplied asset-class alternatives and evaluate the frozen signal. Holdings-level positions, distribution cash flows, liquidity classifications, live market data, and a recorded committee objective are required before it could test every mandate constraint or recommend trades.

## The Portfolio

The constrained inverse-volatility allocation delivers:

| Metric | Equal Weight | Inverse Vol | Constrained (40/60) |
|---|---:|---:|---:|
| Expected return | 6.38% | 5.54% | 6.66% |
| Volatility | 9.80% | 6.80% | 11.12% |
| Net-of-cost (25bps) | 6.13% | 5.29% | 6.41% |

The mechanics probe has the strongest expected return of the three displayed allocations. This does **not** establish that it meets CPI + 4% net of costs over a rolling five-year period: the inputs are course-authored teaching assumptions, not real-return forecasts.

**Mechanical checks pass:** long-only ✓, no leverage (sum = 1) ✓, and 40/60 benchmark alignment ✓. The four asset-class inputs cannot test the $3M government-securities reserve, 90% five-day liquidity, issuer-level 8% cap, turnover limit, or loss-limit response. Those remain committee/holdings-level checks.

**Required committee decision:** choose whether the pilot primarily optimizes distribution funding, benchmark tracking, or the CPI + 4% objective; define what happens after a calendar-year loss-limit breach. Lab 13 identifies this as the decision that must precede portfolio adoption.

## The Signal — Rejected

The ICE BofA US High Yield OAS (BAMLH0A0HYM2) was tested as a timing signal (spread tightening → hold equity; widening → hold T-bills) with a 1-month lag, 0.10% switching cost, and a true holdout.

| Period | Rule Net | Placebo Net | Buy & Hold |
|---|---:|---:|---:|
| Development (Oct 2024–Sep 2025) | +2.31% | +9.29% | +10.36% |
| Holdout (Oct 2025–Sep 2026) | −1.86% | +11.59% | +8.21% |

**Failure rule triggered:** holdout net (−1.86%) trails buy-and-hold (+8.21%) by 10 points. The placebo (flipped signal) outperforms the rule by 13+ points. The signal switches every month (12 of 12), producing 1,200% one-way turnover. The signal as constructed has no demonstrated edge.

## Stress Tests

- USEquity return +1pp: candidate return rises to 6.98%; weights are unchanged.
- USEquity↔IntlEquity correlation 0.75 → 0.90: candidate σ rises from 11.12% to 11.55% (+0.43pp). This is a volatility sensitivity, not proof of compliance with the calendar-year loss statement.
- 35% broad-asset-class cap: does not bind (max weight = 31.6%); this is not the mandate's 8% issuer-level cap.
- Cost 25bps: net return 6.41%; this remains a teaching-input calculation, not evidence that the real-return objective will be achieved.

**Monitoring trigger:** if USEquity↔IntlEquity correlation exceeds 0.85 in a quarterly review, re-run the mechanics analysis and escalate the result. Do not invent an automatic trading response before the committee resolves the mandate ambiguity.

## Conditions and Reversal

| Element | Content |
|---|---|
| **Action** | Defer portfolio adoption; reject OAS signal |
| **Required before adoption** | Committee selects the optimization criterion and loss-limit response |
| **Mechanics probe** | 40% bonds / 60% equities for benchmark alignment only |
| **Most fragile input** | Expected return estimates (synthetic teaching inputs, not forecasts) |
| **Monitoring** | Quarterly mandate review; monthly volatility check |
| **Signal reversal** | New hypothesis registered → tested on months after Sep 2026 → beats B&H and placebo net of costs with < 4 switches/year |
| **Review owner** | Meridian Foundation investment committee |
