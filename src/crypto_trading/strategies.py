"""Multi-factor adaptive strategies per asset class (enhanced v220 with Williams %R & A/D)."""
import pandas as pd
import numpy as np
from typing import List, Dict, Any

def _sma(series: pd.Series, window: int) -> pd.Series:
    return series.rolling(window, min_periods=1).mean()

def _ema(series: pd.Series, span: int) -> pd.Series:
    return series.ewm(span=span, adjust=False).mean()

def _rsi(series: pd.Series, period: int = 14) -> pd.Series:
    delta = series.diff()
    gain = delta.where(delta > 0, 0).rolling(period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(period).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))

def _macd_hist(series: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.Series:
    ema_fast = _ema(series, fast)
    ema_slow = _ema(series, slow)
    macd = ema_fast - ema_slow
    return macd - _ema(macd, signal)

def _bb_pctb(series: pd.Series, window: int = 20, num_std: float = 2.0) -> pd.Series:
    ma = _sma(series, window)
    std = series.rolling(window).std()
    upper = ma + num_std * std
    lower = ma - num_std * std
    return (series - lower) / (upper - lower).replace(0, np.nan)

def _stoch(high: pd.Series, low: pd.Series, close: pd.Series, k: int = 14, d: int = 3) -> pd.Series:
    lowest_low = low.rolling(k).min()
    highest_high = high.rolling(k).max()
    k_line = 100 * (close - lowest_low) / (highest_high - lowest_low).replace(0, np.nan)
    return k_line.rolling(d).mean()

def _atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
    return tr.rolling(period).mean()

def _adx(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    plus_dm = high.diff().where(lambda x: x > 0, 0)
    minus_dm = (-low.diff()).where(lambda x: x > 0, 0)
    tr = _atr(high, low, close, 1)
    plus_di = 100 * (_ema(plus_dm, period) / tr.replace(0, np.nan))
    minus_di = 100 * (_ema(minus_dm, period) / tr.replace(0, np.nan))
    dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0, np.nan)
    return _ema(dx, period)

def _trix(series: pd.Series, period: int = 15) -> pd.Series:
    ema1 = _ema(series, period)
    ema2 = _ema(ema1, period)
    ema3 = _ema(ema2, period)
    return ema3.pct_change() * 100

def _pvt(close: pd.Series, volume: pd.Series) -> pd.Series:
    return (volume * close.pct_change()).cumsum()

def _stc(close: pd.Series, cycle: int = 10, fast: int = 23, slow: int = 50) -> pd.Series:
    macd = _ema(close, fast) - _ema(close, slow)
    stoch_macd = 100 * (macd - macd.rolling(cycle).min()) / (macd.rolling(cycle).max() - macd.rolling(cycle).min()).replace(0, np.nan)
    return _ema(_ema(stoch_macd, cycle // 2), cycle // 2)

def _kvo(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, fast: int = 34, slow: int = 55) -> pd.Series:
    dm = high - low
    trend = np.where(close > close.shift(1), 1, -1)
    cm = pd.Series(trend * dm, index=close.index).cumsum()
    vf = volume * (2 * (cm / dm.replace(0, np.nan) - 1)) * trend
    return _ema(vf, fast) - _ema(vf, slow)

def _ppo(close: pd.Series, fast: int = 12, slow: int = 26) -> pd.Series:
    ema_fast = _ema(close, fast)
    ema_slow = _ema(close, slow)
    return 100 * (ema_fast - ema_slow) / ema_slow.replace(0, np.nan)

def _volume_osc(volume: pd.Series, fast: int = 5, slow: int = 10) -> pd.Series:
    fast_ma = _sma(volume, fast)
    slow_ma = _sma(volume, slow)
    return 100 * (fast_ma - slow_ma) / slow_ma.replace(0, np.nan)

def _mfi(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 14) -> pd.Series:
    typical = (high + low + close) / 3
    raw_mf = typical * volume
    pos_mf = raw_mf.where(typical > typical.shift(1), 0).rolling(period).sum()
    neg_mf = raw_mf.where(typical < typical.shift(1), 0).rolling(period).sum()
    mfr = pos_mf / neg_mf.replace(0, np.nan)
    return 100 - (100 / (1 + mfr))

def _roc(close: pd.Series, period: int = 12) -> pd.Series:
    return close.pct_change(period) * 100

def _cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
    typical = (high + low + close) / 3
    sma = _sma(typical, period)
    mad = typical.rolling(period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
    return (typical - sma) / (0.015 * mad.replace(0, np.nan))

def _force_index(close: pd.Series, volume: pd.Series, period: int = 13) -> pd.Series:
    fi = close.diff() * volume
    return _ema(fi, period)

def _awesome_osc(high: pd.Series, low: pd.Series) -> pd.Series:
    """Awesome Oscillator proxy."""
    median = (high + low) / 2
    return _sma(median, 5) - _sma(median, 34)

def _cmf(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series, period: int = 20) -> pd.Series:
    """Chaikin Money Flow proxy."""
    mfm = ((close - low) - (high - close)) / (high - low).replace(0, np.nan)
    mfv = mfm * volume
    return mfv.rolling(period).sum() / volume.rolling(period).sum().replace(0, np.nan)

def _elder_ray(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 13) -> tuple:
    """Elder Ray Index proxy: Bull Power and Bear Power."""
    ema = _ema(close, period)
    bull_power = high - ema
    bear_power = low - ema
    return bull_power, bear_power

def _bop(open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """Balance of Power proxy."""
    return (close - open_) / (high - low).replace(0, np.nan)

def _rvi(open_: pd.Series, high: pd.Series, low: pd.Series, close: pd.Series, period: int = 10) -> pd.Series:
    """Relative Vigor Index proxy."""
    num = (close - open_).rolling(period).sum()
    den = (high - low).rolling(period).sum().replace(0, np.nan)
    return num / den

def _obv(close: pd.Series, volume: pd.Series) -> pd.Series:
    """On-Balance Volume proxy."""
    direction = np.sign(close.diff()).fillna(0)
    return (direction * volume).cumsum()

def _williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    """Williams %R proxy."""
    highest_high = high.rolling(period).max()
    lowest_low = low.rolling(period).min()
    return -100 * (highest_high - close) / (highest_high - lowest_low).replace(0, np.nan)

def _ad_line(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
    """Accumulation/Distribution Line proxy."""
    clv = ((close - low) - (high - close)) / (high - low).replace(0, np.nan)
    return (clv * volume).cumsum()

def generate_signals(df: pd.DataFrame, asset_class: str = "major") -> List[Dict[str, Any]]:
    if len(df) < 50:
        return []
    close = df["close"]
    high = df["high"]
    low = df["low"]
    open_ = df["open"]
    volume = df["volume"]

    # Core indicators
    rsi = _rsi(close)
    macd_h = _macd_hist(close)
    bb_pct = _bb_pctb(close)
    stoch = _stoch(high, low, close)
    atr = _atr(high, low, close)
    adx = _adx(high, low, close)
    trix = _trix(close)
    pvt = _pvt(close, volume)
    stc = _stc(close)
    kvo = _kvo(high, low, close, volume)
    ppo = _ppo(close)
    vol_osc = _volume_osc(volume)
    mfi = _mfi(high, low, close, volume)
    roc = _roc(close)
    cci = _cci(high, low, close)
    force = _force_index(close, volume)
    ao = _awesome_osc(high, low)
    cmf = _cmf(high, low, close, volume)
    bull_power, bear_power = _elder_ray(high, low, close)
    bop = _bop(open_, high, low, close)
    rvi = _rvi(open_, high, low, close)
    obv = _obv(close, volume)
    wr = _williams_r(high, low, close)
    ad = _ad_line(high, low, close, volume)

    # Multi-horizon with volume-price confluence (enhanced)
    horizons = [5, 10, 20, 50, 100, 200]
    trend_scores = []
    for h in horizons:
        sma = _sma(close, h)
        ema = _ema(close, h)
        vol_conf = np.tanh(volume.rolling(h).mean().iloc[-1] / (volume.mean() + 1e-8) - 1)
        rvi_conf = np.tanh(rvi.iloc[-1] * 2) if not np.isnan(rvi.iloc[-1]) else 0
        wr_conf = np.tanh((wr.iloc[-1] + 50) / 50) if not np.isnan(wr.iloc[-1]) else 0
        trend_scores.append((close.iloc[-1] > sma.iloc[-1]) + (close.iloc[-1] > ema.iloc[-1]) + 0.3 * vol_conf + 0.15 * rvi_conf + 0.1 * wr_conf)
    multi_horizon = np.mean(trend_scores) / 2.55

    # Regime
    vol = close.pct_change().std() * np.sqrt(24)
    regime = "trending" if adx.iloc[-1] > 25 else "high_vol" if vol > 0.04 else "ranging"

    # Asset class weights (refined adaptive for v220)
    base_weights = {
        "trend": 0.19, "momentum": 0.15, "volume": 0.15, "mean_rev": 0.10, "vol": 0.08, "new": 0.33
    }
    if asset_class in ("major", "perp", "layer1", "layer2"):
        base_weights["trend"] += 0.12
        base_weights["new"] += 0.08
    elif asset_class in ("high_vol", "meme", "ai"):
        base_weights["momentum"] += 0.12
        base_weights["volume"] += 0.09
    elif asset_class == "stable":
        base_weights["mean_rev"] += 0.16
    elif asset_class in ("defi", "rwa", "modular"):
        base_weights["volume"] += 0.07
        base_weights["new"] += 0.06

    # Composite score with new indicators
    score = 0.0
    score += base_weights["trend"] * (multi_horizon * 2 - 1)
    score += base_weights["momentum"] * ((rsi.iloc[-1] - 50) / 50 + np.tanh(roc.iloc[-1] / 5) + np.tanh((wr.iloc[-1] + 50) / 50))
    score += base_weights["volume"] * np.tanh(kvo.iloc[-1] / (volume.mean() + 1e-8) + vol_osc.iloc[-1] / 50 + (mfi.iloc[-1] - 50) / 50 + np.tanh(force.iloc[-1] / (volume.mean() * 0.01 + 1e-8)) + np.tanh(cmf.iloc[-1] * 2) + np.tanh(bop.iloc[-1] * 2) + np.tanh(obv.iloc[-1] / (volume.mean() * 10 + 1e-8)) + np.tanh(ad.iloc[-1] / (volume.mean() * 20 + 1e-8)))
    score += base_weights["mean_rev"] * (0.5 - bb_pct.iloc[-1])
    score += base_weights["vol"] * (-atr.iloc[-1] / close.iloc[-1] * 10)
    score += base_weights["new"] * (np.tanh(stc.iloc[-1] / 50) + np.tanh(trix.iloc[-1] * 10) + np.tanh(pvt.iloc[-1] / 1e6) + np.tanh(ppo.iloc[-1] / 2) + np.tanh(mfi.iloc[-1] / 50 - 1) + np.tanh(roc.iloc[-1] / 3) + np.tanh(cci.iloc[-1] / 100) + np.tanh(force.iloc[-1] / 1e5) + np.tanh(ao.iloc[-1] / (close.iloc[-1] * 0.01)) + np.tanh(cmf.iloc[-1] * 3) + np.tanh(bull_power.iloc[-1] / (close.iloc[-1] * 0.02)) + np.tanh(bear_power.iloc[-1] / (close.iloc[-1] * 0.02)) + np.tanh(bop.iloc[-1] * 3) + np.tanh(rvi.iloc[-1] * 5) + np.tanh(obv.iloc[-1] / 1e6) + np.tanh((wr.iloc[-1] + 50) / 50) + np.tanh(ad.iloc[-1] / 1e7)) / 17

    score = np.tanh(score)

    # Anomaly dampening including new extremes
    if abs(stc.iloc[-1]) > 80 or abs(kvo.iloc[-1]) > volume.std() * 3 or abs(ppo.iloc[-1]) > 5 or abs(vol_osc.iloc[-1]) > 50 or abs(mfi.iloc[-1] - 50) > 40 or abs(roc.iloc[-1]) > 15 or abs(cci.iloc[-1]) > 200 or abs(force.iloc[-1]) > volume.std() * close.iloc[-1] * 5 or abs(ao.iloc[-1]) > close.iloc[-1] * 0.05 or abs(cmf.iloc[-1]) > 0.4 or abs(bull_power.iloc[-1]) > close.iloc[-1] * 0.03 or abs(bear_power.iloc[-1]) > close.iloc[-1] * 0.03 or abs(bop.iloc[-1]) > 0.8 or abs(rvi.iloc[-1]) > 0.7 or abs(obv.iloc[-1]) > volume.std() * 20 or abs(wr.iloc[-1]) > 90 or abs(ad.iloc[-1]) > volume.std() * 30:
        score *= 0.50

    signal = "hold"
    if score > 0.20:
        signal = "buy"
    elif score < -0.20:
        signal = "sell"

    return [{
        "timestamp": df["timestamp"].iloc[-1].isoformat() if "timestamp" in df.columns else "",
        "asset_class": asset_class,
        "signal": signal,
        "score": float(score),
        "regime": regime,
        "rsi": float(rsi.iloc[-1]),
        "stc": float(stc.iloc[-1]),
        "kvo": float(kvo.iloc[-1]),
        "ppo": float(ppo.iloc[-1]),
        "vol_osc": float(vol_osc.iloc[-1]),
        "mfi": float(mfi.iloc[-1]),
        "roc": float(roc.iloc[-1]),
        "cci": float(cci.iloc[-1]),
        "force": float(force.iloc[-1]),
        "ao": float(ao.iloc[-1]),
        "cmf": float(cmf.iloc[-1]),
        "bull_power": float(bull_power.iloc[-1]),
        "bear_power": float(bear_power.iloc[-1]),
        "bop": float(bop.iloc[-1]),
        "rvi": float(rvi.iloc[-1]) if not np.isnan(rvi.iloc[-1]) else 0.0,
        "obv": float(obv.iloc[-1]),
        "williams_r": float(wr.iloc[-1]) if not np.isnan(wr.iloc[-1]) else 0.0,
        "ad_line": float(ad.iloc[-1]),
        "version": "220-enhanced"
    }]
