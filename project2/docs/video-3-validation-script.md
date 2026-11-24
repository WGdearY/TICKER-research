# Video 3 — Investment-Committee Presentation

**Target duration:** About 2½ to 3½ minutes; stay under 5 minutes.

**Purpose:** Defend the final decision, evidence, risk, limitations, and committee ask.

**Record with:** Keep a small webcam view visible. Start on the Project 2 app's **Decision** tab, then show **Backtest & Holdout**, **Mandate & Portfolio**, and the decision memo.

## Before Starting

1. Start the app:

   ```sh
   cd "/Users/wgdeary/FIN439 work folder/FIN43900-Fall2026/project2"
   streamlit run app.py
   ```

2. Open `http://localhost:8501`.
3. Open `docs/decision-memo.md` in VS Code as your final visual support.
4. Start the recording with the app's **Decision** tab visible.

## Speech Script

**[Decision tab visible]**

> Good afternoon. This application supports a decision for the Meridian Foundation Reserve. My committee recommendation is to reject the high-yield OAS timing signal and defer adoption of the 60/40 constrained inverse-volatility portfolio.

> I reject the signal because it fails the precommitted evidence standard. In the true twelve-month holdout, the rule returns minus 1.86 percent net of switching costs, compared with plus 8.21 percent for buy-and-hold. The reversed-signal placebo earns plus 11.59 percent. The rule also switches every month, creating excessive turnover. A strategy that loses to both its benchmark and its placebo should not be adopted.

**[Switch to Backtest & Holdout]**

> The backtest uses a one-month lag, so the signal is known before the position is chosen. The design is frozen at a 0.10 percent cost per switch, 0.30 percent monthly T-bill return, and a twelve-month holdout. I do not retune the rule after seeing this failure. A new reversed-signal hypothesis would need a new rule card and future untouched data.

**[Switch to Mandate & Portfolio]**

> On the portfolio side, the 60/40 mechanics probe has a 6.66 percent expected return and 11.12 percent volatility using the supplied teaching inputs. It passes long-only, fully invested, and benchmark-alignment checks. However, these inputs do not prove issuer concentration, the three-million-dollar liquidity reserve, five-day liquidity, turnover, or the calendar-year loss response.

**[Open `docs/decision-memo.md`]**

> Therefore, my committee ask is not to trade today. I ask the committee to choose the primary objective for the pilot: distribution funding, benchmark tracking, or the CPI plus 4 percent objective, and to define a response to a loss-limit breach. Until then, portfolio adoption is deferred and the signal overlay is rejected. Quarterly monitoring should focus on equity correlation and the stated mandate constraints. Thank you.

## Evidence Timestamps to Add After Recording

- Decision and committee ask
- Holdout, benchmark, placebo, and turnover evidence
- Frozen design and no-retuning rule
- Portfolio return/volatility and limitations
- Required committee decision and monitoring trigger
