# Integration Design

The corporate component is the Project 1 NIKE, Inc. (NKE) DCF valuation. The investment component is the Project 2 Meridian Foundation allocation and signal system. Project 2 is reused as the capstone base; it is not a new third system.

## Shared Input

The one material shared input is NKE's expected return. Project 2 reads the US equity-class input from `asset_statistics.csv` as `expected_return` for the `USEquity` record; `engine.load_assets()` stores it as `a["expected_return"]`, and `app.py` passes that value in `returns` to the allocation calculations.

Project 1 does **not** expose one clean expected-return output. Its direct valuation output is `valuation["value_per_share"]` from `run_proforma_nke()` (an FCFE-based intrinsic value per diluted share), with `cost_of_equity` serving as the discount-rate input rather than an expected-return output. The capstone therefore derives an annualized return and, only when the app checkbox is on, replaces the in-memory `USEquity` record's `expected_return` for the allocation calculation. The CSV teaching input is not changed.

## Implemented Derivation

The DCF projects FY2027E–FY2031E, so `horizon_years = 5`. `run_proforma_nke()["valuation"]["value_per_share"]` is **$30.19**. The market-price anchor is **$38.24 at the September 2, 2026 regular-session close**, reported in `NKE_2026-09-03.md` and sourced there to StockAnalysis NKE historical prices, cross-checked against Yahoo Finance historical data.

`engine.implied_expected_return(value_per_share, market_price, horizon_years)` calculates:

```text
((30.19 / 38.24) ** (1 / 5) - 1) * 100 = -4.62%
```

When **Use DCF-implied NKE expected return** is selected, this **−4.62%** annualized return replaces the `USEquity` `expected_return` for the live capstone scenario. When unselected, the application uses the unchanged Project 2 `USEquity` teaching input (8.5%).

## Reconciliation: $48.53 Memo Value vs $30.19 Engine Value

The capstone uses the coded engine value: `run_proforma_nke()["valuation"]["value_per_share"] = $30.19` (unrounded calculation: $30.193264). It is reproducible directly from `proforma_nke.py`.

The two values are not competing outputs from the same DCF specification:

| Item | Project 1 committee memo ($48.53) | Coded pro-forma engine ($30.19) |
|---|---|---|
| Cash-flow model | Five-year **unlevered FCFF**, then enterprise value plus $1,085m net cash | Five-year **FCFE**; net income less capex, inventory/other-working-capital investment, and $500m annual debt repayment |
| Revenue growth FY2027–FY2031 | 3%, 4%, 5%, 4%, 3% | 3%, 4%, 5%, 4%, 3% — the same |
| Profit assumptions | EBIT margins: 9.0%, 10.0%, 11.0%, 11.5%, 12.0%; FCFF: $3,366m, $3,892m, $4,498m, $4,899m, $5,274m | Gross margins: 43.20%, 43.60%, 44.00%, 44.30%, 44.50%; SG&A as % of gross profit: 80.50%, 79.00%, 78.00%, 77.50%, 77.00%; resulting EBIT: $3,283.8m, $3,812.5m, $4,312.4m, $4,663.7m, $4,965.0m and FCFE: $1,742.8m, $2,074.1m, $2,356.5m, $2,681.4m, $2,984.5m |
| Reinvestment / financing | D&A, capex, and incremental NWC specified as 1.6%, 1.7%, and 1.0% of incremental revenue | Depreciation = 15.47% of prior PP&E; capex = 1.5% of revenue; inventory held at 103.36 days; other working capital = 1.0% of incremental revenue; $500m annual debt repayment |
| Discounting and shares | 9.0% WACC; 2.5% terminal growth; 1,481.0m shares | 9.0% cost of equity; 2.5% terminal growth; 1,481.0m shares |

Thus, the identifiable causes are the **different cash-flow model and materially different operating-profit/reinvestment assumptions**, not growth, discount rate, terminal growth, or share count. The values imply opposite conclusions against the $38.24 September 2, 2026 market-price anchor: the memo value of $48.53 indicates NKE is undervalued, while the reproducible engine value of $30.19 indicates NKE is overvalued and produces the capstone's −4.62% implied annualized return.

This skeleton deliberately leaves the Project 2 teaching inputs and frozen backtest unchanged. It does not claim that the current `USEquity` value is already a DCF-implied NKE expected return.
