# Video 2 — Codebase Walkthrough

**Target duration:** About 3 to 4 minutes; stay under 5 minutes.

**Record with:** Keep a small webcam view visible. Open VS Code in `project2/`, Terminal, and the local Streamlit app in your browser.

## Before Starting

Open these files in VS Code: `README.md`, `test_engine.py`, `engine.py`, and `docs/validation-and-ai-use.md`.

In Terminal, run:

```sh
cd "/Users/wgdeary/FIN439 work folder/FIN43900-Fall2026/project2"
```

Copy this command, but do not run it until the recording begins:

```sh
python3 -m unittest -v test_engine.py
```

Start the app before recording with `streamlit run app.py`, then open `http://localhost:8501`.

## Speech Script

**[Open `README.md`]**

> Hi, this is my FIN 439 Project 2 codebase walkthrough. This repository contains a reproducible investment-management application for the Meridian Foundation Reserve. The README gives the setup steps, source boundary, fixed backtest design, decision, and limitations. The project defers portfolio adoption and rejects the timing signal.

**[Terminal visible — run `python3 -m unittest -v test_engine.py`]**

> A reviewer can reproduce the core checks with this command. The project uses Streamlit as its only dependency and requires no credentials, API keys, or live data. These tests check known covariance cells, confirm that the mechanics probe is fully invested with a 40 percent bond and 60 percent equity structure, and reproduce the failed frozen holdout.

**[Open `test_engine.py`]**

> This test file makes the calculation claims inspectable. It checks the covariance formula directly and verifies the holdout numbers before the application presents the decision.

**[Open `engine.py`]**

> The calculation engine loads the asset and signal data, builds the covariance matrix, creates equal-weight and inverse-volatility portfolios, checks the mechanical constraints, and runs the signal backtest. The backtest applies the one-month lag, switching costs, buy-and-hold benchmark, and placebo using the same input panel.

**[Switch to the browser: Mandate & Portfolio tab]**

> The application exposes the visible portfolio output. It compares equal weight, inverse volatility, and the 60/40 mechanics probe, then shows return and correlation stress tests. It labels holdings-level constraints as not testable from four asset-class inputs rather than claiming compliance without evidence.

**[Switch to Backtest & Holdout tab]**

> The signal settings are frozen: a one-month lag, 0.10 percent switching cost, 0.30 percent monthly T-bill return, and a twelve-month holdout. The rule fails the holdout and the placebo beats it, so the application rejects the signal. Thank you.

**[Optional: open `docs/validation-and-ai-use.md`, Locked Changed-Input Record]**

> The changed-input test raises equity correlation from 0.75 to 0.90. Volatility rises from 11.12 to 11.55 percent, matching the pre-run prediction. The key limitation is that these asset-class inputs cannot test holdings-level liquidity, issuer concentration, turnover, or the loss-limit response.

## Evidence Timestamps to Add After Recording

- README and reproducibility instructions
- Live test command and passing result
- Test and engine logic
- Visible portfolio output and limitation label
- Frozen backtest, holdout, and placebo result
- Changed-input result and key limitation
