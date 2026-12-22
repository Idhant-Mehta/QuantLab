# QuantLab V2 · NIFTY market data request

[Data and methods](README.md) · [Version 02](../README.md) · [Home](../../README.md)

## Message to the data provider

Could you share **6–12 consecutive months of one-minute NIFTY 50 spot and option data**, including expired contracts? I’m testing whether synchronized index and option prices improve forecasts of call premiums 1, 5 and 15 minutes ahead. If a full export is difficult, a **20-session sample** spanning multiple expiries would let me check the format and timestamps first. Please include the spot series for the existing sample dates if available.

The most useful options coverage would include both calls and puts, the nearest two expiries and at least five strikes on each side of the at-the-money strike, plus the at-the-money strike itself. Please include the final three days before expiry and expiry day. If you can supply the entire chain, I can select strikes locally.

Please include the best bid and ask with sizes, traded volume, open interest and implied volatility wherever available. If possible, also include the nearest NIFTY futures contract and India VIX. CSV, Parquet or the existing JSON format is fine. Please include a short description of timestamp conventions, units and missing values. Only share data permitted for this research.

## Field checklist

| Priority | Series | Fields |
|---|---|---|
| First | NIFTY 50 spot | Timestamp, open, high, low, close |
| First | NIFTY calls and puts | Timestamp, symbol, underlying, expiry, strike, CE/PE, open, high, low, close, volume |
| First if available | Option quotes | Quote timestamp, best bid, best ask, bid size, ask size, last trade time |
| Next | Open interest and implied volatility | Observation time, time first available, raw open interest, IV, units and source |
| Next | NIFTY futures | Timestamp, symbol, expiry, OHLC, volume and open interest. Supply individual contracts and any roll convention. |
| Optional | Volatility and contract reference | Timestamped India VIX, Greeks with calculation time and method, lot size, tick size, trading calendar and session exceptions |

### Timing and quality

- Specify the time zone and whether timestamps mark the start or end of a bar. If using Unix timestamps, specify seconds or milliseconds.
- Include the earliest time each observation was available if publication is delayed. Preserve native update frequencies for open interest and IV. An end-of-day value must never be copied onto earlier minutes.
- Distinguish a missing record from zero trades. Flag unchanged or carried-forward quotes, auction periods and unusual closes. The original files contain 375- and 385-minute sessions. Please confirm the extra ten minutes in October 2026.
- If supplying a strike subset, document how it was selected. Use information available at the selection time. Preserve contracts that later became illiquid or expired.
- Specify whether volume is per minute or cumulative, whether volume and open interest use lots or units, and whether IV is a fraction or a percentage.

## Research plan

The requested history is a collection target. The 20-session sample is for testing the feed. It cannot establish generalization across market conditions.

1. **Align data by availability.** Match each completed option bar to the latest spot, futures and quote observations available by the forecast time. Track their age and test a one-minute reporting delay.
2. **Change one input group at a time.** Begin with the V1 price models and a direct up/down classifier. Add spot returns and distance from the strike, then quote spreads and sizes, then IV and open interest, then futures. Compare each addition on identical rows.
3. **Keep targets separate.** Score premium error in rupees against the last price and V1. Score directional accuracy and balanced accuracy against V1 and the training-period majority. With bid/ask data, also report the share of moves large enough to exceed a predeclared spread threshold.
4. **Test once on fresh dates.** Reserve the latest 20 previously unseen sessions from the larger delivery, including complete expiry cycles. Keep all strikes for a timestamp together. Use earlier dates for walk-forward selection. Report daily results, uncertainty across trading days and performance near expiry. If the new method fails to beat its benchmark consistently, keep V1 as the reference.

The original data covers 3–14 November 2025 and 26–30 October 2026. All 62 contract sessions are four to eight calendar days from expiry. The three dates used for the V1 final test have already been reviewed and cannot serve as fresh confirmation.
