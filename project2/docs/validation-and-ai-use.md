# Validation and AI Use — Project 2

**Author:** Will Gao | gao713@purdue.edu
**Date:** November 17, 2026
**Course:** FIN 43900 — AI in Finance, Fall 2026

**AI tools used:** Antigravity (Claude) for code generation, debugging, and drafting. All analysis, checks, and investment decisions are the author's.
**This is a course project, a learning demonstration, not investment advice.**

---

## Sources and As-of Boundary

| Source | Content | As-of date | Access |
|---|---|---|---|
| Course-authored synthetic inputs | Asset returns, volatilities, correlations | Oct 2026 (course release) | `data/asset_statistics.csv`, `data/correlation.csv` |
| FRED / ALFRED | BAMLH0A0HYM2 (High Yield OAS) | Downloaded Oct 29, 2026 | [FRED page](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) |
| Signal data | Monthly OAS changes + fund returns | Sep 2024–Sep 2026 | `data/signal_data.csv` |
| Lab 18 training panel | Handout-supplied signal + equity fund | Jan 2025–Jun 2026 | Hardcoded in `backtest.py` (Lab 18) |

**Availability lag:** BAMLH0A0HYM2 is a daily market index with ≤ 1 business day publication lag and no revisions (Lab 17 ADMIT). Monthly values are available by the first business day of the following month.

**Missingness:** None in the signal panel. The seed month (2024-09) has signal but no asset return (by design — provides lag-1 input for 2024-10).

**Revisions:** None for this series. Confirmed via ALFRED vintage comparison (Lab 17): revised count = 0 across all dates tested.

---

## Validation Tests

### 1. Known-Answer / Manual Baseline Checks

| Test | Expected | Actual | Status |
|---|---|---|---|
| cov[GovBond,GovBond] = 0.06 × 1.00 × 0.06 | 0.003600 | 0.003600 | ✅ |
| cov[USEquity,IntlEquity] = 0.18 × 0.75 × 0.20 | 0.027000 | 0.027000 | ✅ |
| EW weights: 4 × 25% = 100% | sum = 1.0 | 1.000000 | ✅ |
| IV weights: sum = 1.0, all ≥ 0 | non-negative, sum 1 | Verified | ✅ |
| Candidate 40/60 split | bond 40%, equity 60% | 40.0% / 60.0% | ✅ |
| Lab 18 training: dev net 6.13%, holdout net −6.09% | Known answer | Exact match | ✅ |
| Lab 18 training placebo: dev 2.16%, holdout 4.88% | Known answer | Exact match | ✅ |
| Lab 18 lag-0 break: dev net 17.72% | Known answer | 17.72% | ✅ |

### 2. Point-in-Time / Leakage Audit

- **BAMLH0A0HYM2:** Daily index, no revisions, ≤ 1 day lag. ALFRED vintage confirms no data was revised post-publication. Lab 17 known answer (5 Oct 2026) matched for all four reference series.
- **Lag enforcement:** Backtest engine uses signal from month t−1 to decide month t's position. Setting lag = 0 produces 17.72% (the known leak), confirming the lag is correctly implemented.
- **future_return embargo:** Not applicable — signal is OAS spread, not a return label.

### 3. Naive Benchmark and True Holdout

- **Baselines:** Equal-weight (6.38%) and inverse-volatility (5.54%) compared before the constrained candidate (6.66%).
- **Holdout:** Last 12 months of signal data (Oct 2025–Sep 2026), run once, never tuned. Rule card committed before holdout execution.

### 4. Costs and Changed-Input Stability

- **Transaction cost:** 0.10% per switch applied in the month of the switch. Holdout: 12 switches in 12 months = 1.20% total switching cost.
- **Portfolio cost:** 25bps annual all-in cost applied to candidate return.
- **Stress tests:** USEquity return ±1pp and correlation 0.75→0.90 are interactive in the app. The 35% broad-asset-class cap is documented as a mechanics test, not an issuer-level mandate test.

### 5. Locked Changed-Input Record

**Prediction written before run, AI off:**

| Field | Value |
|---|---|
| **Input changed** | USEquity↔IntlEquity correlation |
| **Old value** | 0.75 |
| **New value** | 0.90 |
| **Units** | Pearson correlation coefficient (dimensionless, −1 to +1) |
| **Expected output direction** | Portfolio volatility **increases** (less diversification benefit from equity sleeve) |
| **Expected decision effect** | Volatility increases and should be escalated for committee review; the teaching inputs cannot establish a calendar-year loss breach |
| **Precommit timestamp** | 2026-11-17T13:50:00-05:00 (committed before run) |

**Actual result (AI off):**

| Field | Value |
|---|---|
| **Candidate σ (base, corr=0.75)** | 11.12% |
| **Candidate σ (stressed, corr=0.90)** | 11.55% |
| **Delta** | +0.43 percentage points |
| **Direction** | **INCREASE** — matches prediction ✅ |
| **Decision effect** | Volatility increase is modest (+0.43pp). The result does not establish mandate compliance because the loss-limit response remains unresolved and this is not a holdings-level loss model. |
| **Failure diagnosis** | N/A — prediction confirmed. The correlation sensitivity is real but not mandate-breaking at current levels. |

### 6. Reproduction Check

- From the Project 2 directory, run `pip install -r requirements.txt`, `python3 -m unittest -v test_engine.py`, and `streamlit run app.py`.
- The standard-library regression suite checks two covariance cells, the fully invested 40/60 mechanics probe, and the frozen holdout rejection.
- The app has no API keys, accounts, or credentials. Its four tabs expose the portfolio table, data card, backtest/holdout results, and decision record.

### 7. Highest-Risk Counterexample / Failure Test

The signal itself is the highest-risk element, and it **failed**:
- Holdout net (−1.86%) vs. buy-and-hold (+8.21%): −10.07pp shortfall.
- Placebo dominance: the flipped signal earned +11.59% in the holdout.
- This is the most consequential failure: it means the proposed tactical overlay destroys value.
- **Disposition:** Signal rejected. Portfolio adoption remains deferred pending the committee decision documented in the memo.

### 8. Independently Checked AI Output

**AI claim:** "The inverse-volatility allocation within the 40/60 sleeve is the most diversified feasible allocation for this mandate."

**Independent check:** This claim is `assumption-dependent`. Inverse-volatility weighting does not equalize risk contributions when correlations are non-zero. USEquity (31.6% weight, σ=18%, corr=0.75 with IntlEquity) contributes disproportionate variance. A true minimum-variance allocation or risk-parity approach within each sleeve would differ. The IV allocation is a defensible transparent baseline, but calling it "most diversified" is an overstatement.

**Disposition:** Claim qualified. The IV allocation is described as "a transparent mechanics-probe baseline," not "the most diversified."

---

## Material AI Uses

| Use | Tool / Model | Date | Disposition |
|---|---|---|---|
| Engine code generation (`engine.py`) | Antigravity / Claude | Nov 2026 | Output verified against known answers (Lab 14, 18) |
| Streamlit app scaffolding (`app.py`) | Antigravity / Claude | Nov 2026 | Functional testing; all tabs render correct values |
| Decision memo drafting | Antigravity / Claude | Nov 2026 | Numbers cross-checked against engine output |
| Backtest placebo implementation | Antigravity / Claude | Nov 2026 | Verified against Lab 19 known answer (2.16% / 4.88%) |
| Data card drafting (Lab 17) | Antigravity / Claude | Oct 2026 | Three values hand-checked against FRED page |

---

## Limitations

1. **Synthetic inputs:** All portfolio return/volatility/correlation data are course-authored teaching inputs, not real estimates or forecasts. Any portfolio "recommendation" is illustrative only.
2. **Signal sample:** 24 months of signal data (12 dev + 12 holdout) is too short for statistical significance. The rejection is directionally clear but not statistically powered.
3. **Single signal tested:** Only one signal (OAS change) was tested. The selection ledger has one entry. This is honest disclosure, not evidence of rigor.
4. **No optimization:** The constrained IV allocation is not mean-variance optimal. The CIO optimization criterion remains unresolved (Lab 14 escalation).
5. **Bills return assumption:** 0.30% per month is an assumption, not a verified T-bill rate. Sensitivity to this assumption was not formally tested.
