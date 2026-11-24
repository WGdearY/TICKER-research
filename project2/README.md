# Project 2 — Investment Management Application

**Author:** Will Gao | gao713@purdue.edu
**Course:** FIN 43900 — AI in Finance, Fall 2026

**AI tools used:** Antigravity (Claude) for code generation and debugging. Analysis, checks, and investment decisions are the author's.
**This is a course project, a learning demonstration, not investment advice.**

---

## Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/WGdearY/TICKER-research.git
cd TICKER-research/project2

# 2. Install dependencies (Streamlit only)
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py

# 4. Write visible executed output
python3 scripts/project2_summary.py

# 5. Verify the calculation engine
python3 -m unittest -v test_engine.py
```

The app opens in your browser at `http://localhost:8501`. No API keys, accounts, or credentials needed.

---

## What This Is

A **Streamlit web app** that evaluates a portfolio allocation and a timing signal for the Meridian Foundation investment mandate. It integrates work from Labs 13–19:

| Component | Source |
|---|---|
| Mandate (objective, constraints) | Lab 13 |
| Portfolio baselines (EW, IV, constrained) | Lab 14 |
| Stress tests and perturbation | Lab 14/15 |
| Point-in-time rule and data card | Lab 16/17 |
| Frozen rule, holdout, placebo | Lab 18/19 |

### Scope Boundary

This project is a decision-support application, not a trading system. It evaluates the supplied asset-class teaching panel and frozen OAS signal rule. Live security selection, trade execution, issuer-level concentration testing, cash-flow projection, and production monitoring are intentionally outside the supplied data and model scope.

---

## App Tabs

1. **📋 Mandate & Portfolio** — Meridian Foundation mandate card, three portfolio allocations compared, mechanical checks, data limitations, and stress-test results.

2. **📡 Signal & Data Card** — ICE BofA US High Yield OAS data card, point-in-time rule, selection ledger, raw signal data table.

3. **📈 Backtest & Holdout** — Frozen rule card, development and holdout results (rule, placebo, buy-and-hold), failure rule verdict, month-by-month detail.

4. **🏛️ Decision** — Committee recommendation: defer portfolio adoption pending a stated optimization criterion; reject the signal overlay.

---

## Sidebar Controls

| Control | Default | Range | Effect |
|---|---|---|---|
| USEquity return shift | 0 pp | ±3 pp | Stress test on return |
| Equity correlation | 0.75 | 0.30–0.99 | Stress test on correlation |

The backtest is deliberately fixed at a 1-month lag, 0.10% switching cost, 0.30% monthly T-bill return, and a 12-month holdout. Those settings cannot be changed in the app after the holdout has been viewed.

---

## Locked vs. Adjustable

- **Locked:** signal data (`data/signal_data.csv`), point-in-time rule, frozen rule card, holdout results.
- **Adjustable:** portfolio return and correlation stress tests only.
- **Visible:** the stress effect on portfolio return/volatility and the frozen backtest evidence.

---

## File Structure

```
project2/
├── app.py                      # Streamlit web app
├── engine.py                   # Computation engine (portfolio, backtest, mandate)
├── test_engine.py               # Standard-library regression tests
├── requirements.txt            # Dependencies
├── scripts/project2_summary.py # Writes visible executed output
├── outputs/project2_visible_output.json # Executed decision summary
├── data/
│   ├── asset_statistics.csv    # Expected returns and volatilities
│   ├── correlation.csv         # Correlation matrix
│   └── signal_data.csv         # Monthly signal + fund returns
└── docs/
    ├── decision-memo.md        # Investment committee recommendation
    ├── validation-and-ai-use.md # Tests, AI disclosure, Locked Changed-Input Record
    ├── project2-rubric-audit.md # Requirement-to-evidence map
    ├── submission-manifest.csv  # Submission inventory
    └── video-*-script.md        # Recording-ready scripts and transcript text
```

---

## Decision Summary

**Defer portfolio adoption.** The 60/40 constrained inverse-volatility allocation is a transparent, benchmark-aligned mechanics probe, but the Meridian Foundation committee has not yet chosen the pilot's optimization criterion. **Reject** the high-yield OAS timing signal: it failed the holdout and the placebo beat it. See the Decision tab and `docs/decision-memo.md` for the evidence and the required committee decision.
