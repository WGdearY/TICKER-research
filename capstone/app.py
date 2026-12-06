"""
app.py — Project 2: Investment Management Application
FIN 43900 — AI in Finance, Fall 2026
Author: Will Gao (gao713@purdue.edu)

AI tools used: Antigravity (Claude) for code generation and debugging.
Analysis, checks, and investment decisions are the author's.
This is a course project, a learning demonstration, not investment advice.

Run:  streamlit run app.py
"""

import os

import requests
import streamlit as st
from pathlib import Path

from ai_collaborator import draft_memo_paragraph
import engine

# =========================================================================
# CONFIG & DATA LOAD
# =========================================================================

DATA_DIR = Path(__file__).parent / "data"
ASSETS_PATH = str(DATA_DIR / "asset_statistics.csv")
CORR_PATH = str(DATA_DIR / "correlation.csv")
SIGNAL_PATH = str(DATA_DIR / "signal_data.csv")

BOND_INDICES = [0, 1]      # GovBond, CorpBond
EQUITY_INDICES = [2, 3]    # USEquity, IntlEquity
BOND_NAMES = ["GovBond", "CorpBond"]
EQUITY_NAMES = ["USEquity", "IntlEquity"]

# Frozen design from Lab 19.  These settings are intentionally not interactive:
# changing them after viewing the holdout would invalidate the test.
FROZEN_SIGNAL_LAG = 1
FROZEN_SWITCH_COST = 0.10
FROZEN_BILLS_RETURN = 0.30
FROZEN_HOLDOUT_MONTHS = 12
BENCHMARK_BOND_WEIGHT = 0.40
BENCHMARK_EQUITY_WEIGHT = 0.60

# Project 1 NKE pro-forma DCF integration inputs. The valuation uses a
# five-year FY2027E–FY2031E projection and the documented Sep. 2, 2026 close.
NKE_DCF_VALUE_PER_SHARE = 30.19
NKE_MARKET_PRICE = 38.24
NKE_MARKET_PRICE_DATE = "September 2, 2026"
NKE_DCF_HORIZON_YEARS = 5


@st.cache_data
def load_all():
    assets = engine.load_assets(ASSETS_PATH)
    names = [a["asset"] for a in assets]
    corr = engine.load_correlation(CORR_PATH, names)
    signal = engine.load_signal_csv(SIGNAL_PATH)
    return assets, names, corr, signal


assets_data, asset_names, base_corr, signal_data = load_all()

# =========================================================================
# PAGE CONFIG
# =========================================================================

st.set_page_config(page_title="Project 2 — Investment Management", layout="wide")
st.title("📊 Project 2 — Investment Management Application")
st.caption(
    "Meridian Foundation Reserve | Course-authored teaching inputs | "
    "Educational analysis — not investment advice."
)
st.caption(
    "Data: course-authored synthetic teaching inputs, as-of Oct 2026. "
    "Signal: ICE BofA US High Yield OAS (BAMLH0A0HYM2) from FRED/ALFRED."
)

# =========================================================================
# SIDEBAR — ADJUSTABLE CONTROLS
# =========================================================================

st.sidebar.header("⚙️ Scenario Controls")
st.sidebar.info(
    "Frozen backtest: 1-month lag, 0.10% switching cost, 0.30% monthly bills return, and a 12-month holdout."
)
st.sidebar.subheader("Portfolio Stress Test")
return_shift = st.sidebar.slider(
    "USEquity return shift (pp)", -3.0, 3.0, 0.0, 0.5,
    help="Perturbation to USEquity expected return."
)
corr_override = st.sidebar.slider(
    "USEquity↔IntlEquity correlation", 0.30, 0.99, 0.75, 0.05,
    help="Override the equity-equity correlation."
)
use_dcf_implied_return = st.sidebar.checkbox(
    "Use DCF-implied NKE expected return",
    value=False,
    help="Replace the USEquity teaching expected return with the NKE DCF-implied annualized return.",
)

# =========================================================================
# COMPUTATIONS
# =========================================================================

# Apply the optional DCF integration, then the existing stress shift.
if use_dcf_implied_return:
    dcf_implied_return = engine.implied_expected_return(
        NKE_DCF_VALUE_PER_SHARE, NKE_MARKET_PRICE, NKE_DCF_HORIZON_YEARS
    )
    usequity_base_return = next(
        a["expected_return"] for a in assets_data if a["asset"] == "USEquity"
    )
    dcf_assets = engine.perturb_return(
        assets_data, "USEquity", dcf_implied_return - usequity_base_return
    )
    stressed_assets = engine.perturb_return(dcf_assets, "USEquity", return_shift)
    st.info(
        "**DCF-implied NKE expected return active:** "
        f"(({NKE_DCF_VALUE_PER_SHARE:.2f} / {NKE_MARKET_PRICE:.2f}) "
        f"** (1 / {NKE_DCF_HORIZON_YEARS})) − 1 = {dcf_implied_return:.2f}% per year. "
        f"Market price: ${NKE_MARKET_PRICE:.2f} on {NKE_MARKET_PRICE_DATE}."
    )
else:
    # This branch preserves the original Project 2 behavior.
    stressed_assets = engine.perturb_return(assets_data, "USEquity", return_shift)
stressed_corr = engine.perturb_correlation(base_corr, 2, 3, corr_override)

returns = [a["expected_return"] for a in stressed_assets]
vols_pct = [a["volatility"] for a in stressed_assets]
vols_dec = [v / 100 for v in vols_pct]
cov = engine.build_covariance(vols_dec, stressed_corr)

w_ew = engine.equal_weight(len(asset_names))
w_iv = engine.inverse_volatility(vols_pct)
w_cand = engine.constrained_iv(vols_pct, BENCHMARK_BOND_WEIGHT, BENCHMARK_EQUITY_WEIGHT,
                                BOND_INDICES, EQUITY_INDICES)

portfolios = {
    "Equal Weight": w_ew,
    "Inverse Volatility": w_iv,
    "60/40 Mechanics Probe": w_cand,
}

# Signal backtest
dev_start, dev_end, hold_start, hold_end = engine.split_dev_holdout(
    signal_data, FROZEN_HOLDOUT_MONTHS
)

dev_rule = engine.run_backtest(signal_data, dev_start, dev_end, FROZEN_SIGNAL_LAG,
                               FROZEN_SWITCH_COST, FROZEN_BILLS_RETURN, "bills", False)
dev_plac = engine.run_backtest(signal_data, dev_start, dev_end, FROZEN_SIGNAL_LAG,
                               FROZEN_SWITCH_COST, FROZEN_BILLS_RETURN, "bills", True)
hold_rule = engine.run_backtest(signal_data, hold_start, hold_end, FROZEN_SIGNAL_LAG,
                                FROZEN_SWITCH_COST, FROZEN_BILLS_RETURN,
                                dev_rule["final_position"], False)
hold_plac = engine.run_backtest(signal_data, hold_start, hold_end, FROZEN_SIGNAL_LAG,
                                FROZEN_SWITCH_COST, FROZEN_BILLS_RETURN,
                                dev_plac["final_position"], True)

# =========================================================================
# TAB LAYOUT
# =========================================================================

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📋 Mandate & Portfolio",
    "📡 Signal & Data Card",
    "📈 Backtest & Holdout",
    "🏛️ Decision",
    "🤖 AI Collaborator",
])

# ---- TAB 1: MANDATE & PORTFOLIO ----
with tab1:
    st.header("Mandate — Meridian Foundation")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
| Field | Value |
|---|---|
| **Intended user** | Meridian Foundation investment committee |
| **Objective** | CPI + 4% net of costs over rolling 5-year periods |
| **Universe** | GovBond, CorpBond, USEquity, IntlEquity |
| **Horizon** | 7-year policy horizon; quarterly review; annual rebalance |
| **Benchmark** | 40% bonds / 60% equities |
| **Risk measure** | Calendar-year return; loss-limit response is unresolved |
| **Liquidity** | $3M daily-liquid government securities; 90% redeemable within 5 days |
| **Constraints** | Long-only; no borrowing, shorting, or derivatives; issuer ≤ 8%; turnover ≤ 25%/year |
| **Open committee question** | Funding probability, benchmark tracking, or CPI + 4% as the pilot's primary optimization criterion? |
""")
    with col2:
        st.markdown("**Inputs (as-of Oct 2026, course-authored synthetic)**")
        header = "| Asset | E[r] % | σ % | Weight (EW) | Weight (IV) | Weight (Cand) |"
        sep_line = "|---|---:|---:|---:|---:|---:|"
        rows_md = [header, sep_line]
        cand_key = list(portfolios.keys())[2]
        for i, name in enumerate(asset_names):
            rows_md.append(
                f"| {name} | {returns[i]:.1f} | {vols_pct[i]:.1f} | "
                f"{w_ew[i]*100:.1f}% | {w_iv[i]*100:.1f}% | {w_cand[i]*100:.1f}% |"
            )
        st.markdown("\n".join(rows_md))

    st.subheader("Portfolio Comparison")

    comp_header = "| Portfolio | " + " | ".join(asset_names) + " | E[r] % | σ % |"
    comp_sep = "|---|" + "---:|" * len(asset_names) + "---:|---:|"
    comp_rows = [comp_header, comp_sep]

    for pname, w in portfolios.items():
        pr = engine.portfolio_return(w, returns)
        pv = engine.portfolio_volatility(w, cov)
        wstr = " | ".join(f"{x*100:.1f}%" for x in w)
        comp_rows.append(f"| {pname} | {wstr} | {pr:.2f} | {pv:.2f} |")
    st.markdown("\n".join(comp_rows))

    # Net of cost
    cand_ret = engine.portfolio_return(w_cand, returns)
    cand_net = cand_ret - 0.25  # 25bps annual cost
    st.caption(f"Candidate net-of-cost (25bps annual): {cand_net:.2f}%")

    st.subheader("Mechanical Checks and Limits")

    for pname, w in portfolios.items():
        checks = engine.check_mandate(
            w, asset_names, BOND_INDICES, EQUITY_INDICES,
            BENCHMARK_BOND_WEIGHT, BENCHMARK_EQUITY_WEIGHT, tolerance=0.05,
        )
        pr = engine.portfolio_return(w, returns)
        checks.append({
            "rule": "CPI + 4% objective",
            "status": "NOT TESTABLE",
            "detail": f"E[r] = {pr:.2f}% is a teaching input, not a 5-year real-return forecast.",
        })

        all_pass = all(c["status"] == "PASS" for c in checks if c["status"] != "NOT TESTABLE")
        verdict = "✅ MECHANICS PASS" if all_pass else "❌ MECHANICS FAIL"
        with st.expander(f"**{pname}** — {verdict}"):
            for c in checks:
                icon = "✅" if c["status"] == "PASS" else "❌"
                if c["status"] == "NOT TESTABLE":
                    icon = "⚪"
                st.write(f"{icon} {c['rule']}: {c['detail']}")

    st.warning(
        "Issuer concentration, the $3M government-securities reserve, 90% five-day liquidity, "
        "turnover, and the calendar-year loss response require holdings and cash-flow data. "
        "They cannot be certified from four asset-class teaching inputs."
    )

    # Stress summary
    if return_shift != 0.0 or corr_override != 0.75:
        st.subheader("Stress Test Active")
        if return_shift != 0.0:
            st.info(f"USEquity return shifted by {return_shift:+.1f}pp → {returns[2]:.1f}%")
        if corr_override != 0.75:
            cand_vol_base = engine.portfolio_volatility(
                w_cand, engine.build_covariance(vols_dec, base_corr)
            )
            cand_vol_stress = engine.portfolio_volatility(w_cand, cov)
            st.info(
                f"USEquity↔IntlEquity corr: 0.75 → {corr_override:.2f} | "
                f"Candidate σ: {cand_vol_base:.2f}% → {cand_vol_stress:.2f}%"
            )

# ---- TAB 2: SIGNAL & DATA CARD ----
with tab2:
    st.header("Signal: ICE BofA US High Yield OAS (BAMLH0A0HYM2)")

    st.markdown("""
### Data Card

| Field | Evidence or value |
|---|---|
| **Source and link** | ICE BofA US High Yield Master II OAS; [FRED](https://fred.stlouisfed.org/series/BAMLH0A0HYM2) |
| **What it measures** | Option-adjusted spread of HY index over Treasuries (%) |
| **Units** | Percent (3.50 = 350 bps) |
| **Frequency** | Daily (business days) |
| **Publication lag** | ≤ 1 business day |
| **Revisions** | None — market-observed index, not revised once published |
| **As-of rule** | Month-end value as known by next business day; Lab 17 ADMIT |
| **Download date** | Oct 29, 2026 |
| **Admission** | **ADMIT** — daily, no lag, no revisions (Lab 17) |

### Point-in-Time Rule (Lab 16/17)
A signal value is admissible only if `available_time ≤ decision_time`. For BAMLH0A0HYM2:
month-end values are published next business day. At monthly rebalance frequency, lag is
effectively zero. Verified via ALFRED vintage comparison (Lab 17): revised count = 0.

### Selection Ledger

| # | Rule description | Dev net | Holdout net | Disposition |
|---|---|---:|---:|---|
| 1 | OAS change > 0 (spread tightening) → equity; lag 1; cost 0.10% | +2.31% | −1.86% | **Rejected** — failure rule triggered, placebo dominates |

No other rules were tried on this holdout. The holdout was run once, never tuned.
""")

    # Show signal data table
    st.subheader("Signal Data (as-of filtered)")
    sig_header = "| Month | Signal (OAS Δ) | Fund Return % |"
    sig_sep = "|---|---:|---:|"
    sig_rows = [sig_header, sig_sep]
    for m, s, r in signal_data:
        rstr = f"{r:.1f}" if r is not None else "—"
        sig_rows.append(f"| {m} | {s:+.2f} | {rstr} |")
    st.markdown("\n".join(sig_rows))

# ---- TAB 3: BACKTEST & HOLDOUT ----
with tab3:
    st.header("Backtest & Holdout (Locked)")

    st.markdown(f"""
### Frozen Rule Card

| Field | Value |
|---|---|
| **Signal** | Month-end OAS change (inverted: tightening = positive) |
| **Rule** | Signal > 0 → equity; otherwise T-bills |
| **Lag** | {FROZEN_SIGNAL_LAG} month |
| **Cost** | {FROZEN_SWITCH_COST:.2f}% per switch |
| **Bills** | {FROZEN_BILLS_RETURN:.2f}% / month |
| **Development** | {dev_start} to {dev_end} |
| **Holdout** | {hold_start} to {hold_end} (run once, never tuned) |
| **Benchmark** | Buy-and-hold equity fund |
| **Failure rule** | Stop if holdout net trails buy-and-hold |
""")

    # Results table
    st.subheader("Results")

    res_header = "| Period | Rule Gross | Rule Net | Placebo Net | Buy & Hold | Switches |"
    res_sep = "|---|---:|---:|---:|---:|---:|"
    res_rows = [res_header, res_sep,
        f"| Development ({dev_start}–{dev_end}) | {dev_rule['gross_pct']:.2f}% | "
        f"{dev_rule['net_pct']:.2f}% | {dev_plac['net_pct']:.2f}% | "
        f"{dev_rule['bh_pct']:.2f}% | {dev_rule['switches']} |",
        f"| Holdout ({hold_start}–{hold_end}) | {hold_rule['gross_pct']:.2f}% | "
        f"{hold_rule['net_pct']:.2f}% | {hold_plac['net_pct']:.2f}% | "
        f"{hold_rule['bh_pct']:.2f}% | {hold_rule['switches']} |",
    ]
    st.markdown("\n".join(res_rows))

    # Failure rule
    failure_triggered = hold_rule["net_pct"] < hold_rule["bh_pct"]
    placebo_beats = hold_plac["net_pct"] > hold_rule["net_pct"]

    if failure_triggered:
        st.error(
            f"🛑 **FAILURE RULE TRIGGERED:** Holdout net ({hold_rule['net_pct']:.2f}%) "
            f"< Buy-and-hold ({hold_rule['bh_pct']:.2f}%)"
        )
    else:
        st.success(
            f"✅ **Failure rule NOT triggered:** Holdout net ({hold_rule['net_pct']:.2f}%) "
            f"≥ Buy-and-hold ({hold_rule['bh_pct']:.2f}%)"
        )

    if placebo_beats:
        st.warning(
            f"⚠️ **Placebo beats rule:** Placebo holdout net ({hold_plac['net_pct']:.2f}%) "
            f"> Rule holdout net ({hold_rule['net_pct']:.2f}%)"
        )
    else:
        st.info(
            f"Rule beats placebo: Rule ({hold_rule['net_pct']:.2f}%) "
            f"> Placebo ({hold_plac['net_pct']:.2f}%)"
        )

    st.info(
        "The one-month lag is intentional. A same-month (lag-0) version would use information "
        "unavailable at the decision point and is excluded from the decision."
    )

    # Detail tables
    with st.expander("Month-by-month detail — Development"):
        d_header = "| Month | Signal Mo | Signal | Position | Equity % | Gross % | Cost % | Net % |"
        d_sep = "|---|---|---:|---|---:|---:|---:|---:|"
        d_rows = [d_header, d_sep]
        for d in dev_rule["detail"]:
            sig_str = f"{d['signal']:.1f}" if d['signal'] is not None else "—"
            d_rows.append(
                f"| {d['month']} | {d['signal_month']} | {sig_str} | {d['position']} | "
                f"{d['equity_ret']:.1f} | {d['gross_ret']:.1f} | {d['cost']:.2f} | {d['net_ret']:.2f} |"
            )
        st.markdown("\n".join(d_rows))

    with st.expander("Month-by-month detail — Holdout"):
        h_header = "| Month | Signal Mo | Signal | Position | Equity % | Gross % | Cost % | Net % |"
        h_sep = "|---|---|---:|---|---:|---:|---:|---:|"
        h_rows = [h_header, h_sep]
        for d in hold_rule["detail"]:
            sig_str = f"{d['signal']:.1f}" if d['signal'] is not None else "—"
            h_rows.append(
                f"| {d['month']} | {d['signal_month']} | {sig_str} | {d['position']} | "
                f"{d['equity_ret']:.1f} | {d['gross_ret']:.1f} | {d['cost']:.2f} | {d['net_ret']:.2f} |"
            )
        st.markdown("\n".join(h_rows))

# ---- TAB 4: DECISION ----
with tab4:
    st.header("Committee Decision")

    cand_ret_val = engine.portfolio_return(w_cand, returns)
    cand_vol_val = engine.portfolio_volatility(w_cand, cov)

    st.markdown(f"""
### Recommendation: REJECT the Signal — DEFER Portfolio Adoption

**Portfolio action: DEFER adoption.** The 60/40 constrained inverse-volatility allocation
is a transparent mechanics probe aligned with the benchmark, but Lab 13 leaves the CIO's
optimization criterion unresolved. It cannot become an adopted allocation until the committee
chooses whether the pilot prioritizes distribution funding, benchmark tracking, or CPI + 4%.

- Expected return: {cand_ret_val:.2f}% | Volatility: {cand_vol_val:.2f}%
- Net-of-cost (25bps): {cand_ret_val - 0.25:.2f}%
- Mechanical long-only, budget, and 40/60 checks pass; holdings-level mandate checks remain open

**Signal action: REJECT.** The high-yield OAS timing signal failed the holdout test:
- Holdout net ({hold_rule['net_pct']:.2f}%) trails buy-and-hold ({hold_rule['bh_pct']:.2f}%)
  by {hold_rule['bh_pct'] - hold_rule['net_pct']:.1f} percentage points.
- The placebo (flipped signal) beats the rule by
  {hold_plac['net_pct'] - hold_rule['net_pct']:.1f} points in the holdout.
- Excessive turnover: {hold_rule['switches']} switches in {FROZEN_HOLDOUT_MONTHS} months.

No signal overlay is supported. Portfolio adoption requires the committee decision above.

---

### Conditions and Monitoring

| Element | Content |
|---|---|
| **Action** | Defer portfolio adoption; reject OAS signal overlay |
| **Required committee decision** | Choose the pilot's primary optimization criterion and define a loss-limit response before adoption |
| **Mechanics-probe structure** | Bonds 40%, Equity 60% (benchmark alignment only; not an adoption range) |
| **Monitoring trigger** | If USEquity↔IntlEquity correlation exceeds 0.85 in quarterly review, re-run the mechanics analysis |
| **Reversal condition** | Signal may be reconsidered if: (a) reversed hypothesis registered with new rule card, (b) tested on months after Sep 2026, (c) beats B&H and placebo net of costs with < 4 switches/year |
| **Review owner** | Meridian Foundation investment committee |
""")

    st.markdown("---")
    st.caption(
        "Will Gao | gao713@purdue.edu | FIN 43900 Fall 2026 | "
        "Built with AI help (Antigravity/Claude). Education, not investment advice."
    )

# ---- TAB 5: AI COLLABORATOR ----
with tab5:
    st.header("AI Collaborator")
    st.caption(
        "The figures below are calculated by the application. AI is used only to draft "
        "plain-English text from those supplied results."
    )

    # All figures shown on this tab are built from application inputs and engine results,
    # never from an AI response.
    ai_dcf_implied_return = engine.implied_expected_return(
        NKE_DCF_VALUE_PER_SHARE, NKE_MARKET_PRICE, NKE_DCF_HORIZON_YEARS
    )
    dcf_summary = {
        "value_per_share": NKE_DCF_VALUE_PER_SHARE,
        "market_price": NKE_MARKET_PRICE,
        "market_price_date": NKE_MARKET_PRICE_DATE,
        "implied_annual_return_pct": ai_dcf_implied_return,
    }
    signal_summary = {
        "development_net_pct": dev_rule["net_pct"],
        "holdout_net_pct": hold_rule["net_pct"],
        "decision": (
            "REJECTED"
            if hold_rule["net_pct"] < hold_rule["bh_pct"]
            else "NOT REJECTED"
        ),
    }

    dcf_col, signal_col = st.columns(2)
    with dcf_col:
        st.subheader("DCF summary")
        st.markdown(
            f"- Value per share: ${dcf_summary['value_per_share']:.2f}\n"
            f"- Market price: ${dcf_summary['market_price']:.2f} on "
            f"{dcf_summary['market_price_date']}\n"
            f"- Implied annual return: {dcf_summary['implied_annual_return_pct']:.2f}%"
        )
    with signal_col:
        st.subheader("Signal summary")
        st.markdown(
            f"- Development net: {signal_summary['development_net_pct']:+.2f}%\n"
            f"- Holdout net: {signal_summary['holdout_net_pct']:+.2f}%\n"
            f"- Decision: {signal_summary['decision']}"
        )

    if not os.getenv("GENAI_API_KEY"):
        st.warning(
            "No GENAI_API_KEY set — paste your key into capstone/.env (never commit it)"
        )
    elif st.button("Draft memo paragraph with AI"):
        try:
            drafted_text = draft_memo_paragraph(
                dcf_summary, signal_summary, model="gpt-oss:120b"
            )
        except (requests.RequestException, RuntimeError) as error:
            st.error(f"Unable to draft memo paragraph: {error}")
        else:
            st.subheader("AI-drafted text — verify before use")
            st.write(drafted_text)
