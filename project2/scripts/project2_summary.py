"""Write the visible executed output for FIN 439 Project 2.

Run from the project2 directory:
    python3 scripts/project2_summary.py
"""

import json
import sys
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_DIR))

import engine


def main() -> None:
    data_dir = PROJECT_DIR / "data"
    assets = engine.load_assets(str(data_dir / "asset_statistics.csv"))
    names = [asset["asset"] for asset in assets]
    correlation = engine.load_correlation(str(data_dir / "correlation.csv"), names)
    signal = engine.load_signal_csv(str(data_dir / "signal_data.csv"))

    returns = [asset["expected_return"] for asset in assets]
    vols_pct = [asset["volatility"] for asset in assets]
    covariance = engine.build_covariance([value / 100 for value in vols_pct], correlation)

    equal_weight = engine.equal_weight(len(names))
    inverse_vol = engine.inverse_volatility(vols_pct)
    mechanics_probe = engine.constrained_iv(vols_pct, 0.40, 0.60, [0, 1], [2, 3])

    dev_start, dev_end, hold_start, hold_end = engine.split_dev_holdout(signal, 12)
    dev_rule = engine.run_backtest(signal, dev_start, dev_end, 1, 0.10, 0.30, "bills")
    dev_placebo = engine.run_backtest(signal, dev_start, dev_end, 1, 0.10, 0.30, "bills", True)
    hold_rule = engine.run_backtest(signal, hold_start, hold_end, 1, 0.10, 0.30, dev_rule["final_position"])
    hold_placebo = engine.run_backtest(
        signal, hold_start, hold_end, 1, 0.10, 0.30, dev_placebo["final_position"], True
    )

    def portfolio_row(label, weights):
        return {
            "label": label,
            "weights_pct": {name: round(weight * 100, 2) for name, weight in zip(names, weights)},
            "expected_return_pct": round(engine.portfolio_return(weights, returns), 2),
            "volatility_pct": round(engine.portfolio_volatility(weights, covariance), 2),
        }

    output = {
        "project": "FIN 439 Project 2 — Investment Management Application",
        "as_of": "2026-10 course teaching inputs; signal panel through 2026-09",
        "intended_user": "Meridian Foundation investment committee",
        "decision": {
            "portfolio": "DEFER adoption pending a committee-selected optimization objective and loss-limit response.",
            "signal": "REJECT the OAS timing overlay after failed holdout and placebo comparison.",
        },
        "portfolio_comparison": [
            portfolio_row("Equal Weight", equal_weight),
            portfolio_row("Inverse Volatility", inverse_vol),
            portfolio_row("60/40 Mechanics Probe", mechanics_probe),
        ],
        "frozen_backtest": {
            "lag_months": 1,
            "switch_cost_pct": 0.10,
            "bills_return_pct_per_month": 0.30,
            "development": {"start": dev_start, "end": dev_end, "rule": dev_rule, "placebo": dev_placebo},
            "holdout": {"start": hold_start, "end": hold_end, "rule": hold_rule, "placebo": hold_placebo},
        },
        "validation": {
            "covariance_govbond_govbond": covariance[0][0],
            "covariance_usequity_intlequity": covariance[2][3],
            "holdout_failure_rule_triggered": hold_rule["net_pct"] < hold_rule["bh_pct"],
            "placebo_beats_rule": hold_placebo["net_pct"] > hold_rule["net_pct"],
        },
        "limitations": [
            "Course-authored teaching inputs are not live investment forecasts.",
            "Four asset-class inputs cannot test issuer concentration, cash reserve, five-day liquidity, turnover, or loss-limit response.",
            "The 24-month signal sample is too short for statistical significance.",
        ],
    }

    output_dir = PROJECT_DIR / "outputs"
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "project2_visible_output.json"
    output_path.write_text(json.dumps(output, indent=2) + "\n")
    print(f"Wrote {output_path.relative_to(PROJECT_DIR)}")
    print(f"Signal holdout net: {hold_rule['net_pct']:.2f}% | Buy-and-hold: {hold_rule['bh_pct']:.2f}%")


if __name__ == "__main__":
    main()
