# Cross-Component Test — DCF Valuation vs Signal vs Mandate

## Purpose

Test how the three components interact when the DCF checkbox is toggled:
(1) the Project 1 DCF valuation feeds the USEquity expected return and moves
the candidate portfolio's expected return; (2) the HY OAS signal produces a
backtest verdict; (3) the mandate objective is CPI + 4% net of costs.

Prediction, written before recomputing: toggling DCF ON changes only the
candidate expected return (weights and volatility are fixed by volatility,
not by expected return); the signal verdict does not depend on the DCF
toggle; and the DCF-ON candidate cannot meet CPI + 4% under any
non-negative CPI.

## Method

Recomputed Dec 6, 2026 from the committed `engine.py` and data CSVs
(commit b9c6de0), using the same functions and frozen settings the app
runs: 1-month lag, 0.10% switching cost, 0.30% monthly bills return,
12-month holdout. Every value below reproduces the Dec 4 live-app
readings exactly.

Candidate: 60/40 constrained inverse-volatility weights — GovBond 24.00%,
CorpBond 16.00%, USEquity 31.5789%, IntlEquity 28.4211%.
Development period: Oct 2024 – Sep 2025. Holdout period: Oct 2025 – Sep 2026.

## Test 1 — DCF toggle moves expected return only

| Checkbox | Candidate E[r] | Volatility | Net of cost (25 bps) |
|---|---|---|---|
| OFF | 6.66% | 11.12% | 6.41% |
| ON (DCF-implied USEquity return −4.62%) | 2.51% | 11.12% | 2.26% |
| Change | −4.14 pp | 0.00 pp | −4.14 pp |

Weights are unchanged because constrained-IV weights are fixed by
volatility, and volatility is unchanged because the toggle touches only
the expected-return input, not the covariance matrix. Prediction matched.

## Test 2 — Signal verdict is independent of the DCF toggle

The backtest takes only the signal data, lag, cost, and bills return as
inputs; the DCF return never enters it. The verdict is REJECTED with the
toggle either way.

| Period | Rule net | Placebo net | Buy-and-hold | Switches |
|---|---|---|---|---|
| Development | +2.31% | +9.29% | +10.36% | 11 |
| Holdout | −1.86% | +11.59% | +8.21% | 12 |

Failure rule (holdout net < buy-and-hold): triggered — holdout net −1.86%
trails buy-and-hold +8.21% by 10.07 pp. The placebo (flipped signal) beats
the rule by 13.45 pp in the holdout, and beats buy-and-hold itself by
3.39 pp. Note also that the rule already trailed buy-and-hold in
development (+2.31% vs +10.36%); the failure rule only fires on the
holdout, but the development shortfall is part of the same picture.

## Test 3 — Mandate arithmetic (CPI + 4%)

- DCF ON, net 2.26%: the CPI + 4% objective is met only if CPI ≤ −1.74%,
  i.e. only under deflation. Under any non-negative CPI, the DCF-ON
  candidate fails the objective arithmetically.
- DCF OFF, net 6.41%: the objective is met only if CPI ≤ 2.41%.

Limit, stated plainly: the app marks the CPI + 4% objective
"NOT TESTABLE" because E[r] is a teaching input, not a 5-year
real-return forecast. This test shows arithmetic only. It does NOT certify
a mandate pass or fail, and the DCF-ON shortfall is a statement about the
teaching inputs, not a forecast that a real portfolio would miss CPI + 4%.

## The contradiction and its resolution

Apparent contradiction: the DCF says NKE is overvalued (implied return
−4.62% per year), while the signal's development period was positive
(+2.31%) — yet the signal is REJECTED. The resolution is that the two
components are independent evidence about different things. The DCF is a
valuation claim about one stock's price versus its fundamentals. The
signal is a timing claim about high-yield spreads that failed
out-of-sample (holdout net −1.86% vs buy-and-hold +8.21%). They point in
the same direction — both argue against adding equity exposure on this
evidence — but neither causes the other, and they must not be merged into
a single reason. The AI draft's "outweighed by" error (see
validation-and-ai-use.md, Challenged case) came from merging them.

Decision implication, matching the app's Decision tab: DEFER portfolio
adoption, REJECT the signal. The DCF-ON candidate's 2.26% net versus
CPI + 4% is one more arithmetic reason the candidate cannot be presented
as meeting the mandate — but the binding reason for DEFER remains the
unresolved optimization criterion (Lab 13), not the DCF number.

## Verdict

PASS, with the stated limit: the components interact exactly as
predicted — the DCF toggle moves expected return only, the signal verdict
is independent of the toggle, and the mandate arithmetic is as shown.
No component changes another component's verdict.
