# AIxTech Crypto Trading System v220-Enhanced

> Enhanced paper-only automated cryptocurrency trading information system with advanced multi-factor adaptive strategies per asset class, refined indicators (Williams %R proxy, Accumulation/Distribution Line proxy, enhanced multi-horizon adaptive weighting with volume-price confluence), advanced anomaly detection, and strengthened zero-trust cyber/data security architecture. Research and educational purposes only. Builds on v219 and prior + modular patterns from zeekiankok92.

**Disclaimer:** No live order execution, no withdrawal permissions, no financial advice. Cryptocurrency trading involves substantial risk of loss. This is a paper-only information and signal system.

## Overview
Further enhancements over v219:

- Added Williams %R proxy for overbought/oversold momentum
- Added Accumulation/Distribution Line (A/D) proxy for volume-weighted accumulation
- Refined multi-horizon trend confluence with further adaptive weighting and volume-price influence incorporating new proxies
- Improved anomaly detection incorporating new indicators (Williams %R extremes, A/D divergences)
- Strengthened zero-trust security: expanded secret redaction (more AI-agent, RWA, restaking, modular DA, newer L2/L3, Grok/xAI, abstract/solana-svm, trading-bot, and yield/perp patterns), tighter volume entropy, continuity, and spike checks
- Synthetic data mode by default for CI and safe development
- Modular structure for extensibility, inspired by zeekiankok92 AI harness patterns

## Quick Start
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
PYTHONPATH=src python -m crypto_trading demo
PYTHONPATH=src python -m crypto_trading demo --asset-class defi
PYTHONPATH=src python -m crypto_trading demo --asset-class perp
PYTHONPATH=src python -m crypto_trading demo --asset-class layer2
PYTHONPATH=src python -m crypto_trading demo --asset-class meme
PYTHONPATH=src python -m crypto_trading demo --asset-class high_vol
PYTHONPATH=src python -m crypto_trading demo --asset-class ai
```

## Architecture
See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Strategies
See [docs/trading-strategies.md](docs/trading-strategies.md).

## Security
See [SECURITY.md](SECURITY.md).

## Licence
MIT
