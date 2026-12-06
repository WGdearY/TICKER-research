"""
engine.py — Project 2: Investment Management Application — Computation Engine
FIN 43900 — AI in Finance, Fall 2026
Author: Will Gao (gao713@purdue.edu)

All portfolio construction, backtest, stress-test, and mandate-check logic.
Standard library + csv only. The Streamlit app imports this module.
"""

from __future__ import annotations
import csv
import math
from pathlib import Path
from typing import Optional

# =========================================================================
# SECTION 1 — PORTFOLIO CONSTRUCTION
# =========================================================================

def load_assets(path: str) -> list[dict]:
    """Load asset_statistics.csv → list of {asset, expected_return, volatility}."""
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            rows.append({
                "asset": r["asset"],
                "expected_return": float(r["expected_return"]),
                "volatility": float(r["volatility"]),
            })
    return rows


def load_correlation(path: str, assets: list[str]) -> list[list[float]]:
    """Load correlation.csv → n×n matrix aligned with asset order."""
    raw = {}
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            name = r[""]
            raw[name] = {k: float(v) for k, v in r.items() if k != ""}
    n = len(assets)
    corr = [[0.0]*n for _ in range(n)]
    for i, a in enumerate(assets):
        for j, b in enumerate(assets):
            corr[i][j] = raw[a][b]
    return corr


def build_covariance(vols: list[float], corr: list[list[float]]) -> list[list[float]]:
    """cov[i][j] = sigma_i * rho_ij * sigma_j (vols in decimal)."""
    n = len(vols)
    cov = [[0.0]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            cov[i][j] = vols[i] * corr[i][j] * vols[j]
    return cov


def portfolio_return(weights: list[float], returns: list[float]) -> float:
    """Weighted expected return (percent)."""
    return sum(w * r for w, r in zip(weights, returns))


def portfolio_volatility(weights: list[float], cov: list[list[float]]) -> float:
    """Portfolio standard deviation (percent) — cov in decimal²."""
    n = len(weights)
    var = 0.0
    for i in range(n):
        for j in range(n):
            var += weights[i] * weights[j] * cov[i][j]
    return math.sqrt(var) * 100  # convert back to percent


def implied_expected_return(value_per_share: float, market_price: float,
                            horizon_years: float) -> float:
    """Annualized DCF-implied return in percent over the stated horizon."""
    if value_per_share <= 0 or market_price <= 0:
        raise ValueError("value_per_share and market_price must be positive")
    if horizon_years <= 0:
        raise ValueError("horizon_years must be positive")
    return ((value_per_share / market_price) ** (1 / horizon_years) - 1) * 100


def equal_weight(n: int) -> list[float]:
    return [1.0 / n] * n


def inverse_volatility(vols: list[float]) -> list[float]:
    inv = [1.0 / v for v in vols]
    s = sum(inv)
    return [x / s for x in inv]


def constrained_iv(vols: list[float], bond_target: float, equity_target: float,
                   bond_indices: list[int], equity_indices: list[int]) -> list[float]:
    """
    Inverse-vol within bond and equity sleeves, scaled to bond/equity targets.
    bond_target + equity_target should == 1.0.
    """
    n = len(vols)
    weights = [0.0] * n

    bond_inv = [1.0 / vols[i] for i in bond_indices]
    bond_s = sum(bond_inv)
    for k, i in enumerate(bond_indices):
        weights[i] = (bond_inv[k] / bond_s) * bond_target

    eq_inv = [1.0 / vols[i] for i in equity_indices]
    eq_s = sum(eq_inv)
    for k, i in enumerate(equity_indices):
        weights[i] = (eq_inv[k] / eq_s) * equity_target

    return weights


# =========================================================================
# SECTION 2 — MANDATE CHECK
# =========================================================================

def check_mandate(
    weights: list[float],
    asset_names: list[str],
    bond_indices: list[int],
    equity_indices: list[int],
    bond_target: float,
    equity_target: float,
    tolerance: float = 0.05,
    max_single: float = 1.0,  # per-asset cap (1.0 = no cap)
    leverage: bool = False,
) -> list[dict]:
    """
    Returns list of {rule, status, detail} dicts.
    """
    checks = []

    # Long-only
    all_pos = all(w >= -1e-9 for w in weights)
    checks.append({"rule": "Long-only", "status": "PASS" if all_pos else "FAIL",
                    "detail": f"min weight = {min(weights):.4f}"})

    # Sum to one (no leverage)
    s = sum(weights)
    checks.append({"rule": "No leverage (sum=1)", "status": "PASS" if abs(s - 1.0) < 1e-6 else "FAIL",
                    "detail": f"sum = {s:.6f}"})

    # Bond/equity split
    bond_w = sum(weights[i] for i in bond_indices)
    eq_w = sum(weights[i] for i in equity_indices)
    bond_ok = abs(bond_w - bond_target) <= tolerance
    eq_ok = abs(eq_w - equity_target) <= tolerance
    checks.append({"rule": f"Bond target ({bond_target*100:.0f}%±{tolerance*100:.0f}%)",
                    "status": "PASS" if bond_ok else "FAIL",
                    "detail": f"bond weight = {bond_w*100:.1f}%"})
    checks.append({"rule": f"Equity target ({equity_target*100:.0f}%±{tolerance*100:.0f}%)",
                    "status": "PASS" if eq_ok else "FAIL",
                    "detail": f"equity weight = {eq_w*100:.1f}%"})

    # Single-asset cap
    for i, w in enumerate(weights):
        if w > max_single + 1e-9:
            checks.append({"rule": f"Single-asset cap ({max_single*100:.0f}%)",
                            "status": "FAIL",
                            "detail": f"{asset_names[i]} = {w*100:.1f}%"})
    if all(w <= max_single + 1e-9 for w in weights):
        checks.append({"rule": f"Single-asset cap ({max_single*100:.0f}%)",
                        "status": "PASS",
                        "detail": f"max = {max(weights)*100:.1f}%"})

    return checks


# =========================================================================
# SECTION 3 — BACKTEST ENGINE
# =========================================================================

def load_signal_csv(path: str) -> list[tuple]:
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            month = r["month"].strip()
            signal = float(r["signal"].strip())
            ret_str = r["asset_return_pct"].strip()
            ret = None if ret_str in ("", "None", "NA") else float(ret_str)
            rows.append((month, signal, ret))
    return rows


def run_backtest(
    data: list[tuple],
    start_month: str,
    end_month: str,
    lag: int,
    cost_pct: float,
    bills_pct: float,
    initial_position: str,
    flip_signal: bool = False,
) -> dict:
    month_idx = {row[0]: i for i, row in enumerate(data)}
    months = [row[0] for row in data if row[2] is not None]
    months = [m for m in months if start_month <= m <= end_month]

    position = initial_position
    gross_cum = 1.0
    net_cum = 1.0
    bh_cum = 1.0
    switches = 0
    detail = []

    for m in months:
        idx = month_idx[m]
        equity_ret = data[idx][2]

        signal_idx = idx - lag
        if signal_idx < 0:
            signal_val = None
            new_position = position
        else:
            signal_val = data[signal_idx][1]
            sv = -signal_val if flip_signal else signal_val
            new_position = "equity" if sv > 0 else "bills"

        switched = (new_position != position)
        if switched:
            switches += 1
        position = new_position

        gross_ret = equity_ret if position == "equity" else bills_pct
        cost = cost_pct if switched else 0.0
        net_ret = gross_ret - cost

        gross_cum *= (1 + gross_ret / 100)
        net_cum *= (1 + net_ret / 100)
        bh_cum *= (1 + equity_ret / 100)

        detail.append({
            "month": m,
            "signal_month": data[signal_idx][0] if signal_idx >= 0 else "—",
            "signal": data[signal_idx][1] if signal_idx >= 0 else None,
            "position": position,
            "equity_ret": equity_ret,
            "gross_ret": gross_ret,
            "cost": cost,
            "net_ret": net_ret,
        })

    return {
        "gross_pct": (gross_cum - 1) * 100,
        "net_pct": (net_cum - 1) * 100,
        "bh_pct": (bh_cum - 1) * 100,
        "switches": switches,
        "final_position": position,
        "detail": detail,
    }


def split_dev_holdout(data: list[tuple], holdout_months: int):
    tradeable = [r for r in data if r[2] is not None]
    dev_start = tradeable[0][0]
    dev_end = tradeable[-(holdout_months + 1)][0]
    hold_start = tradeable[-holdout_months][0]
    hold_end = tradeable[-1][0]
    return dev_start, dev_end, hold_start, hold_end


# =========================================================================
# SECTION 4 — PERTURBATION / STRESS TESTS
# =========================================================================

def perturb_return(assets: list[dict], asset_name: str, delta_pct: float) -> list[dict]:
    """Shift one asset's expected return by delta_pct percentage points."""
    out = []
    for a in assets:
        d = dict(a)
        if d["asset"] == asset_name:
            d["expected_return"] += delta_pct
        out.append(d)
    return out


def perturb_correlation(corr: list[list[float]], i: int, j: int,
                        new_val: float) -> list[list[float]]:
    """Replace corr[i][j] and corr[j][i] with new_val."""
    n = len(corr)
    out = [row[:] for row in corr]
    out[i][j] = new_val
    out[j][i] = new_val
    return out
