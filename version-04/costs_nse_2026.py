"""Indicative one-lot NIFTY premium round trips for the study window."""
import numpy as np
import pandas as pd


def get_nifty_lot_size(expiries):
    return np.where(pd.to_datetime(expiries) > pd.Timestamp("2025-12-30"), 65, 75)


def get_sell_stt_rate(dates):
    return np.where(pd.to_datetime(dates) >= pd.Timestamp("2026-04-01"), 0.0015, 0.0010)


def compute_nse_trade_pnl(dates, entry_px, exit_px, signal, brokerage_per_order=20.,
                          slippage_per_side=.15, *, expiries=None):
    signal = np.asarray(signal)
    if not np.isin(signal, [-1, 0, 1]).all():
        raise ValueError("Invalid side")
    take = signal != 0
    entry, exit_ = np.asarray(entry_px)[take], np.asarray(exit_px)[take]
    if not (np.isfinite(entry).all() and np.isfinite(exit_).all()):
        raise ValueError("A selected trade has missing prices")
    long = signal[take] == 1
    buy, sell = np.where(long, entry, exit_), np.where(long, exit_, entry)
    lots = get_nifty_lot_size(dates if expiries is None else expiries)[take]
    stt = get_sell_stt_rate(dates)[take] * sell
    service = 2 * brokerage_per_order / lots + (.0003553 + .000001) * (buy + sell)
    cost = stt + .00003 * buy + 1.18 * service + 2 * slippage_per_side
    gross = sell - buy
    net = gross - cost
    loss = -net[net < 0].sum()
    def avg(values):
        return float(np.mean(values)) if values.size else None
    return dict(trades=int(take.sum()), win_rate=avg((net > 0) * 100),
                gross_per_unit=avg(gross), cost_per_unit=avg(cost), net_per_unit=avg(net),
                total_inr=float((net * lots).sum()),
                profit_factor=float(net[net > 0].sum() / loss) if loss else None)

