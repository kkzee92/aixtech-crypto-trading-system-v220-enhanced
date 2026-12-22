# Trading Strategies - v220 Enhanced

## Overview
Multi-factor adaptive strategies tailored per asset class. Combines trend, momentum, volatility, volume, and regime information into a scored signal (buy/sell/hold).

## Key Indicators (implemented)
- RSI, MACD histogram, Bollinger %B, Stochastic, ATR, ADX
- TRIX proxy, PVT proxy
- Schaff Trend Cycle (STC) proxy, Klinger Volume Oscillator (KVO) proxy
- Percentage Price Oscillator (PPO) proxy, Volume Oscillator proxy
- Money Flow Index (MFI) proxy, Rate of Change (ROC) proxy
- Commodity Channel Index (CCI) proxy, Force Index proxy
- Awesome Oscillator (AO) proxy, Chaikin Money Flow (CMF) proxy
- Elder Ray Index (Bull/Bear Power) proxy, Balance of Power (BOP) proxy
- Relative Vigor Index (RVI) proxy, On-Balance Volume (OBV) proxy (from v219)
- **New in v220:** Williams %R proxy, Accumulation/Distribution Line (A/D) proxy
- Multi-horizon trend (5/10/20/50/100/200) with SMA/EMA + adaptive weighting per regime/asset class + volume influence + price-volume confluence (enhanced with Williams/%R/A/D)
- Regime classification (trending / high_vol / ranging)
- Anomaly detection with extremes across indicators including new ones

## Asset-Class Specific Weighting
Refined weights emphasizing:
- Higher trend + multi-horizon/STC/TRIX/PPO/MFI/ROC/CCI/AO/Elder Ray/RVI/Williams for major/perp/layer
- Higher momentum + volume/KVO/Volume Osc/MFI/Force Index/CMF/BOP/OBV/A/D for high_vol/meme/ai
- Higher mean-reversion + volume for stable
- Elevated volume and new factors for defi/rwa/modular

## Scoring & Signals
Composite tanh-normalized score with adaptive thresholds and anomaly dampening (now including Williams %R/A/D extremes).

All signals informational only. Paper-trading focused. No execution.
