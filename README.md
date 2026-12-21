# AUREN risk dashboard - external API integration demo

Standalone, zero-dependency Python 3 client for the live **AUREN Risk API**
(`POST https://auren-api-8yrq.onrender.com/risk`). It scores four demo
portfolios, prints a ranked table, and writes a static HTML report.

MIT licensed. No wallet connect, no private keys, no backend. Read-only.

## Run

```bash
python3 auren_risk_dashboard.py                 # table + dashboard.html
python3 auren_risk_dashboard.py --json raw.json # also dump raw responses
```

No pip install. Standard library only (`urllib`, `json`, `time`, `argparse`).

## Live output (captured 2026-12-21 14:1x UTC)

```
portfolio          score level       vol      mdd  top_w
Big Tech + ETH        65 High     25.54%  -32.62%   0.40
Equal-weight 4        15 Low      25.07%  -24.71%   0.25
Crypto heavy         100 High     46.01%  -69.12%   0.50
Dividend + gold       35 Medium   15.24%  -15.50%   0.40
```

Reasons returned by the API for "Big Tech + ETH" (NVDA 40 / MSFT 30 /
GOOGL 15 / ETH-USD 15):

```
Largest holding is 40% (over 30%); Behaves like only 3.4 assets;
Worst past fall was -33% (deeper than -30%); 85% sits in one sector
```

## What it calls

| endpoint | method | purpose |
| --- | --- | --- |
| `/risk` | POST | score, volatility, drawdown, sector exposure, stress |

Request body (same shape the docs use):

```json
{"weights": {"NVDA": 40, "MSFT": 30, "GOOGL": 15, "ETH-USD": 15}, "period": "2y"}
```

## Notes

- Retries 4x with backoff: the Render service cold-starts and can take ~25s.
- The script exits non-zero if the live API cannot be reached, so the run is
  falsifiable rather than silently mocked.
- Browser dashboards hosted outside `*.vercel.app` currently get no
  `Access-Control-Allow-Origin` from the API (reported upstream:
  https://github.com/Ayush441-python/AUREN/issues/661). This demo therefore
  runs as a CLI client and writes a static report instead of fetching from
  page JavaScript.

## Links

- AUREN repo: https://github.com/Ayush441-python/AUREN
- AUREN API docs: https://auren-api-8yrq.onrender.com/docs
- AUREN risk dashboard: https://auren-api-8yrq.onrender.com/dashboard
