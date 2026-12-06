AI used: Antigravity (Claude) was used for the inherited Project 2 code generation and debugging; OpenAI Codex was used to create the capstone integration documentation, optional DCF-implied return wiring, reconciliation, and this validation record.

The analysis and decision are the author's; this is education, not investment advice.

# Validation and AI Use Record

## Locked Changed-Input Record — DCF Checkbox

### Change scope and lock

**Changed input:** the `Use DCF-implied NKE expected return` checkbox in `app.py`.

When off, the application retains the copied Project 2 `USEquity` expected-return teaching input of 8.5%. When on, it substitutes `engine.implied_expected_return(30.19, 38.24, 5) = -4.617424%` for the live allocation calculation only. The CSV teaching inputs are not edited. The locked signal data and frozen backtest settings (one-month lag, 0.10% switching cost, 0.30% monthly bills return, and 12-month holdout) are unchanged.

### Prediction — written before running the app

This prediction was calculated without opening Streamlit, using the capstone engine functions: `load_assets`, `load_correlation`, `build_covariance`, `constrained_iv`, `portfolio_return`, `portfolio_volatility`, and `implied_expected_return`.

The constrained inverse-volatility 60/40 candidate weights are fixed by volatility, not expected return:

```text
GovBond  = 0.240000000
CorpBond = 0.160000000
USEquity = 0.315789474
IntlEquity = 0.284210526
```

**Checkbox OFF prediction**

```text
Candidate E[r]
= 0.24(4.0%) + 0.16(5.5%) + 0.315789474(8.5%) + 0.284210526(7.5%)
= 6.655789%  (displayed as 6.66%)

Candidate volatility = 11.117363%  (displayed as 11.12%)
```

**Checkbox ON prediction**

```text
DCF-implied USEquity return
= ((30.19 / 38.24) ** (1 / 5) - 1) * 100
= -4.617424%

Candidate E[r]
= 0.24(4.0%) + 0.16(5.5%) + 0.315789474(-4.617424%) + 0.284210526(7.5%)
= 2.513445%  (displayed as 2.51%)

Candidate volatility = 11.117363%  (displayed as 11.12%)
```

**Prediction:** turning the checkbox on lowers the candidate expected return by **4.142344 percentage points** (6.655789% − 2.513445%) while leaving the candidate volatility unchanged at 11.117363%, because the integration changes only expected return and the portfolio weights/covariance matrix are unchanged.

### Observed result

Run on Dec 4, 2026, in the Streamlit app (`streamlit run app.py`, capstone folder). Checkbox OFF first, then ON. Both readings taken from the Portfolio Comparison table on the Mandate & Portfolio tab, 60/40 Mechanics Probe row.

```text
Checkbox OFF: Candidate E[r] = 6.66%, volatility = 11.12%
               (candidate net-of-cost, 25 bps annual: 6.41%)
Checkbox ON:  Candidate E[r] = 2.51%, volatility = 11.12%
               (candidate net-of-cost, 25 bps annual: 2.26%)
```

**Match:** both observed values equal the predictions exactly (OFF 6.66% / 11.12%; ON 2.51% / 11.12%). Turning the checkbox on lowered the observed candidate expected return by 4.15 percentage points (6.66% − 2.51%) with volatility unchanged, as predicted. The portfolio weights were unchanged (GovBond 24.0%, CorpBond 16.0%, USEquity 31.6%, IntlEquity 28.4%) in both states.

## AI Collaborator (Step 4b)

The AI component is `capstone/ai_collaborator.py :: draft_memo_paragraph`. It receives
the DCF and signal summaries produced by the application and returns a short draft memo
paragraph for human review.

**Guard rule:** all displayed and decision-relevant numbers come from application and
engine code. The AI drafts text only; its response is never used as a source for figures,
calculations, or the decision.

## Challenged case

The AI draft states that the signal is REJECTED because the +2.31% development net impact is "outweighed by" a "larger" −1.86% holdout net impact. This reasoning is wrong: in magnitude, +2.31% is larger than −1.86%, so the holdout impact cannot outweigh the development impact. The REJECTED conclusion still stands, but for a different reason — the signal fails the holdout-vs-buy-and-hold rule, not because one number outweighs the other. The DCF figures in the same draft were verified correct: intrinsic value $30.19, market price $38.24, implied annual return −4.62%.

