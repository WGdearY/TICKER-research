# Decision Memo — Capstone: Integrated Financial Analysis System

**Author:** Will Gao | gao713@purdue.edu
**Date:** December 6, 2026
**Course:** FIN 43900 — AI in Finance, Fall 2026

**AI tools used:** Antigravity (Claude) for code generation and debugging; OpenAI Codex for the capstone integration skeleton, the DCF-implied expected-return wiring, and the reconciliation of the two Project 1 DCF values; gpt-oss:120b through Purdue GenAI Studio for drafting memo text only. Analysis, checks, and investment decisions are the author's.
**This is a course project, a learning demonstration, not investment advice.**

---

## Recommendation

**DEFER portfolio adoption** until the Meridian Foundation committee selects the pilot's optimization criterion and defines the loss-limit response. The constrained inverse-volatility 60/40 allocation remains a benchmark-aligned mechanics probe, not an adopted allocation. **REJECT** the high-yield OAS timing signal as a tactical overlay. **DEFER the system itself for decision use** — it is a working prototype that can compare the supplied alternatives and test the frozen signal, but it cannot certify the mandate objective, so it should not be used to make real allocation decisions yet.

## The Mandate

The Meridian Foundation seeks CPI + 4% net of costs over rolling five-year periods. This system uses a four-asset-class teaching universe (GovBond, CorpBond, USEquity, IntlEquity) to study mechanics. The governing mandate also requires long-only investing, no borrowing/shorting/derivatives, a $3M daily-liquid government-securities reserve, 90% five-day liquidity, issuer concentration at or below 8%, annual turnover at or below 25% absent approval, and quarterly review.

### Scope Boundary

This application is decision support, not a trading system. It can compare the supplied asset-class alternatives, evaluate the frozen signal, and show what the Project 1 DCF implies for the portfolio. Holdings-level positions, distribution cash flows, liquidity classifications, live market data, and a recorded committee objective are required before it could test every mandate constraint or recommend trades.

## The Integration — NKE DCF Meets the Allocation

Project 1 valued NIKE (NKE) twice. The memo value is $48.53 (five-year unlevered FCFF plus $1,085m net cash, WACC 9.0%). The engine value is $30.19 (five-year FCFE: net income less capex, inventory and other working-capital investment, and $500m annual debt repayment, cost of equity 9.0%). Same revenue growth (3/4/5/4/3%), same 2.5% terminal growth, same 1,481.0m shares — the gap is the cash-flow model and the profit/reinvestment assumptions, not growth, discount rate, terminal growth, or share count. The two values imply opposite conclusions against the $38.24 market price (September 2, 2026 close): the memo says undervalued, the engine says overvalued. The system uses the engine value because it is the live calculation in the code.

The DCF feeds the allocation through one shared input. When the checkbox is on, the USEquity expected return (teaching input 8.5%) is replaced by the DCF-implied return: (($30.19 / $38.24) ^ (1/5) − 1) × 100 = −4.62% per year over five years. The CSV is never edited; only the in-memory input changes. Full mapping and reconciliation: `INTEGRATION.md`.

The Locked Changed-Input Record tested this before the run. AI-off prediction: checkbox OFF, candidate E[r] 6.66%, volatility 11.12%; checkbox ON, E[r] 2.51%, volatility 11.12%, a −4.14pp change driven entirely by the USEquity input. Observed on Dec 4, 2026: OFF 6.66% / 11.12%, ON 2.51% / 11.12% — both values matched the prediction exactly. (Note: the prediction was written before the run; it was committed to GitHub together with the observed results on Dec 6, not in a separate pre-run commit. See `validation-and-ai-use.md`.)

| Candidate (60/40 constrained-IV) | E[r] | Volatility | Net of cost (25 bps) |
|---|---:|---:|---:|
| DCF checkbox OFF | 6.66% | 11.12% | 6.41% |
| DCF checkbox ON | 2.51% | 11.12% | 2.26% |

Weights are unchanged by the toggle (GovBond 24.00%, CorpBond 16.00%, USEquity 31.58%, IntlEquity 28.42%) because constrained-IV weights are fixed by volatility, and volatility is unchanged because the toggle touches only the expected-return input.

**Mandate arithmetic:** with the DCF on, net 2.26% meets CPI + 4% only if CPI ≤ −1.74%, i.e. only under deflation. With the DCF off, net 6.41% meets it only if CPI ≤ 2.41%. But the application marks the CPI + 4% objective NOT TESTABLE: E[r] is a teaching input, not a five-year real-return forecast. These are arithmetic statements about the teaching inputs, not a forecast that a real portfolio would or would not meet CPI + 4%.

**Mechanical checks pass:** long-only, no leverage (sum = 1), and 40/60 benchmark alignment. The four asset-class inputs cannot test the $3M government-securities reserve, 90% five-day liquidity, issuer-level 8% cap, turnover limit, or loss-limit response. Those remain committee/holdings-level checks.

**Required committee decision:** choose whether the pilot primarily optimizes distribution funding, benchmark tracking, or the CPI + 4% objective; define what happens after a calendar-year loss-limit breach. Lab 13 identifies this as the decision that must precede portfolio adoption. It — not the DCF number — is the binding reason for DEFER.

## Edition A — the pre-model view

Before any model, my Edition A view (October 27, 2026) was Watch/Defer: at around $38, I would not initiate. If the turnaround works and gross margins recover toward 44%, fair value is $45–50; if China stays weak and Nike Direct keeps shrinking, fair value is $28–32. The boundary is this: Edition A is judgment before any model; Edition B is what the models say. The engine DCF value of $30.19 sits inside Edition A's downside range, and the memo DCF value of $48.53 sits inside the upside range — the two models bracket the pre-model range rather than contradicting it. The DEFER recommendation is consistent with Edition A's preliminary Watch/Defer.

## The Signal — Rejected

The ICE BofA US High Yield OAS (BAMLH0A0HYM2) was tested as a timing signal (spread tightening → hold equity; widening → hold T-bills) with a 1-month lag, 0.10% switching cost, and a true holdout. Data: ICE BofA US High Yield Index Option-Adjusted Spread (BAMLH0A0HYM2) via FRED (Federal Reserve Bank of St. Louis), public data; signal data as of September 30, 2026.

| Period | Rule Net | Placebo Net | Buy & Hold |
|---|---:|---:|---:|
| Development (Oct 2024–Sep 2025) | +2.31% | +9.29% | +10.36% |
| Holdout (Oct 2025–Sep 2026) | −1.86% | +11.59% | +8.21% |

**Failure rule triggered:** holdout net (−1.86%) trails buy-and-hold (+8.21%) by 10.07 points. The placebo (flipped signal) outperforms the rule by 13.45 points in the holdout and beats buy-and-hold itself by 3.39 points. The signal switches every month (12 of 12), producing 1,200% one-way turnover. The signal as constructed has no demonstrated edge. Note the rule already trailed buy-and-hold in development (+2.31% vs +10.36%); the failure rule only fires on the holdout, but the development shortfall is part of the same picture.

## Cross-Component Test

The DCF says NKE is overvalued (implied −4.62% per year); the signal is REJECTED after a positive development period. The two are independent evidence about different things — a valuation claim about one stock's price versus its fundamentals, and a timing claim about high-yield spreads that failed out of sample. They point in the same direction, both arguing against adding equity exposure on this evidence, but neither causes the other, and they must not be merged into a single reason. The signal verdict does not change when the DCF toggle moves, and the DCF value does not change with the signal. Full record: `docs/cross-component-test.md`.

## AI Collaborator

The load-bearing AI component is `ai_collaborator.py`, function `draft_memo_paragraph`, model gpt-oss:120b through Purdue GenAI Studio. It drafts plain-English text from figures the application already calculated. Guard rule: all displayed and decision-relevant numbers come from application and engine code; the AI response is never a source for figures, calculations, or the decision. One documented case where I challenged the AI draft — it claimed the +2.31% development result was "outweighed by" a "larger" −1.86% holdout result, which is wrong on magnitude — is recorded in `validation-and-ai-use.md`.

## How My Thinking Changed

I started with AI doing most of the building: the Project 2 code was inherited, and Codex set up the capstone skeleton. I then took the decisions over myself — I chose the DCF integration over the other options, set the Locked Record predictions before running anything, and challenged the AI draft when its reasoning was wrong. Now the split is AI plus human together: AI drafts text and wires code, I verify every number independently and make the call. The DEFER recommendation is mine; the system did not make it for me.

## Stress Tests

- USEquity return +1pp: candidate return rises to 6.97%; weights are unchanged.
- USEquity↔IntlEquity correlation 0.75 → 0.90: candidate σ rises from 11.12% to 11.55% (+0.43pp). This is a volatility sensitivity, not proof of compliance with the calendar-year loss statement.
- 35% broad-asset-class cap: does not bind (max weight = 31.58%); this is not the mandate's 8% issuer-level cap.
- Cost 25bps: net return 6.41% (DCF off) / 2.26% (DCF on); both remain teaching-input calculations, not evidence that the real-return objective will be achieved.

**Monitoring trigger:** if USEquity↔IntlEquity correlation exceeds 0.85 in a quarterly review, re-run the mechanics analysis and escalate the result. Do not invent an automatic trading response before the committee resolves the mandate ambiguity.

## Conditions and Reversal

| Element | Content |
|---|---|
| **Action** | Defer portfolio adoption; reject OAS signal; defer the system for decision use |
| **Required before adoption** | Committee selects the optimization criterion and loss-limit response |
| **Mechanics probe** | 40% bonds / 60% equities for benchmark alignment only |
| **Most fragile input** | Expected return estimates (synthetic teaching inputs, not forecasts) |
| **What the system cannot establish** | CPI + 4% pass/fail; issuer concentration; $3M reserve; 90% liquidity; turnover; calendar-year loss response |
| **Monitoring** | Quarterly mandate review; monthly volatility check |
| **Signal reversal** | New hypothesis registered → tested on months after Sep 2026 → beats B&H and placebo net of costs with < 4 switches/year |
| **DCF re-check** | If NKE fundamentals or the market price move materially, re-run the DCF. A positive implied return would raise the candidate E[r] but would not by itself reverse DEFER — the binding reason is the unresolved optimization criterion |
| **Review owner** | Meridian Foundation investment committee |
