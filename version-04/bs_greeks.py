import numpy as np

SQRT_2 = np.sqrt(2.0)
INV_SQRT_2PI = 1.0 / np.sqrt(2.0 * np.pi)


def _norm_cdf(x: np.ndarray) -> np.ndarray:
    # High-accuracy Abramowitz & Stegun approximation (vectorized)
    x = np.asarray(x, dtype=np.float64)
    sign = np.sign(x)
    ax = np.abs(x) / SQRT_2
    t = 1.0 / (1.0 + 0.3275911 * ax)
    poly = t * (
        0.254829592
        + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429)))
    )
    erf_approx = 1.0 - poly * np.exp(-ax * ax)
    return 0.5 * (1.0 + sign * erf_approx)


def _norm_pdf(x: np.ndarray) -> np.ndarray:
    return INV_SQRT_2PI * np.exp(-0.5 * x * x)


def bs_price_and_greeks(
    S: np.ndarray,
    K: np.ndarray,
    T: np.ndarray,
    r: float,
    sigma: np.ndarray,
    is_call: np.ndarray,
) -> dict:
    T = np.maximum(T, 1e-6)
    sigma = np.clip(sigma, 1e-4, 5.0)
    sqrt_T = np.sqrt(T)

    d1 = (np.log(S / K) + (r + 0.5 * sigma * sigma) * T) / (sigma * sqrt_T)
    d2 = d1 - sigma * sqrt_T

    nd1 = _norm_cdf(d1)
    nd2 = _norm_cdf(d2)
    n_md1 = _norm_cdf(-d1)
    n_md2 = _norm_cdf(-d2)
    pdf_d1 = _norm_pdf(d1)
    disc = np.exp(-r * T)

    call_px = S * nd1 - K * disc * nd2
    put_px = K * disc * n_md2 - S * n_md1
    price = np.where(is_call, call_px, put_px)

    delta = np.where(is_call, nd1, nd1 - 1.0)
    gamma = pdf_d1 / (S * sigma * sqrt_T)
    vega = (S * pdf_d1 * sqrt_T) / 100.0  # per 1% IV change

    theta_call = -(S * pdf_d1 * sigma) / (2.0 * sqrt_T) - r * K * disc * nd2
    theta_put = -(S * pdf_d1 * sigma) / (2.0 * sqrt_T) + r * K * disc * n_md2
    theta = np.where(is_call, theta_call, theta_put) / 365.0  # per calendar day

    return {"price": price, "delta": delta, "gamma": gamma, "theta": theta, "vega": vega}


def implied_volatility_vec(
    market_px: np.ndarray,
    S: np.ndarray,
    K: np.ndarray,
    T: np.ndarray,
    is_call: np.ndarray,
    r: float = 0.065,
    n_iter: int = 25,
) -> np.ndarray:
    S = np.asarray(S, dtype=np.float64)
    K = np.asarray(K, dtype=np.float64)
    T = np.asarray(T, dtype=float)
    px = np.asarray(market_px, dtype=np.float64)
    is_call = np.asarray(is_call, dtype=bool)

    disc = np.exp(-r * T)
    intrinsic = np.where(is_call, np.maximum(S - K * disc, 0.0), np.maximum(K * disc - S, 0.0))
    valid = ((px > intrinsic + 1e-3) & (px < np.where(is_call, S, K * disc))
             & (T > 0) & (S > 0) & (K > 0))

    low = np.full_like(px, 0.01)
    high = np.full_like(px, 4.00)
    sigma = np.full_like(px, 0.18)

    for _ in range(n_iter):
        res = bs_price_and_greeks(S, K, T, r, sigma, is_call)
        diff = res["price"] - px
        done = ~valid | (np.abs(diff) < 1e-6)
        if done.all():
            break
        high = np.where(diff > 0, sigma, high)
        low = np.where(diff <= 0, sigma, low)

        vega_raw = res["vega"] * 100.0
        newton_step = sigma - diff / np.maximum(vega_raw, 1e-6)
        in_bounds = (newton_step > low) & (newton_step < high)
        sigma = np.where(done, sigma, np.where(in_bounds, newton_step, 0.5 * (low + high)))

    error = bs_price_and_greeks(S, K, T, r, sigma, is_call)["price"] - px
    return np.where(valid & (np.abs(error) < 0.001), sigma, np.nan)

