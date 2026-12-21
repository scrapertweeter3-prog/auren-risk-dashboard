#!/usr/bin/env python3
"""AUREN Risk API external dashboard demo (zero third-party dependencies).

Calls the live AUREN production API (POST /risk) for one or more portfolios,
prints a ranked risk table, writes a self-contained HTML report, and exits
non-zero if the live API cannot be reached.  Read-only: no wallet, no keys.

Usage:
  python3 auren_risk_dashboard.py                 # default demo portfolios
  python3 auren_risk_dashboard.py --json out.json # also dump raw responses
"""
import argparse
import json
import sys
import time
import urllib.error
import urllib.request

API = "https://auren-api-8yrq.onrender.com"

PORTFOLIOS = [
    ("Big Tech + ETH", {"NVDA": 40, "MSFT": 30, "GOOGL": 15, "ETH-USD": 15}),
    ("Equal-weight 4", {"NVDA": 25, "AAPL": 25, "MSFT": 25, "SPY": 25}),
    ("Crypto heavy", {"BTC-USD": 50, "ETH-USD": 30, "SOL-USD": 20}),
    ("Dividend + gold", {"JPM": 40, "JNJ": 30, "GLD": 30}),
]


def call_risk(weights, period="2y", retries=4):
    body = json.dumps({"weights": weights, "period": period}).encode()
    last = None
    for attempt in range(retries):
        req = urllib.request.Request(
            API + "/risk", data=body,
            headers={"Content-Type": "application/json", "Accept": "application/json"},
            method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.loads(r.read().decode())
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            last = e
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"live API unreachable after {retries} tries: {last}")


def row(name, d):
    return {
        "portfolio": name,
        "score": d.get("score"),
        "level": d.get("level"),
        "volatility": d.get("volatility"),
        "max_drawdown": d.get("max_drawdown"),
        "top_weight": (d.get("concentration") or {}).get("top_weight"),
        "reasons": d.get("reasons") or [],
        "stress_broad_selloff": (d.get("stress") or {}).get("Broad selloff"),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", help="write raw API responses to this file")
    args = ap.parse_args()

    results, raw = [], {}
    for name, w in PORTFOLIOS:
        d = call_risk(w)
        raw[name] = d
        results.append(row(name, d))

    print(f"{'portfolio':<18}{'score':>6} {'level':<7}{'vol':>8}{'mdd':>9}{'top_w':>7}")
    for r in results:
        print(f"{r['portfolio']:<18}{r['score']:>6} {str(r['level']):<7}"
              f"{(r['volatility'] or 0):>8.2%}{(r['max_drawdown'] or 0):>9.2%}"
              f"{(r['top_weight'] or 0):>7.2f}")
    for r in results:
        if r["reasons"]:
            print(f"\n{r['portfolio']}: " + "; ".join(r["reasons"]))

    html = ["<!doctype html><meta charset='utf-8'><title>AUREN external risk dashboard</title>",
            "<h1>AUREN risk API - external dashboard</h1>",
            "<p>Live POST /risk results. Analytics only, not investment advice.</p>",
            "<table border=1 cellpadding=4><tr><th>portfolio</th><th>score</th><th>level</th>"
            "<th>vol</th><th>max drawdown</th><th>top weight</th><th>reasons</th></tr>"]
    for r in results:
        html.append("<tr><td>{portfolio}</td><td>{score}</td><td>{level}</td><td>{vol:.2%}</td>"
                    "<td>{mdd:.2%}</td><td>{tw:.2f}</td><td>{why}</td></tr>".format(
                        portfolio=r["portfolio"], score=r["score"], level=r["level"],
                        vol=r["volatility"] or 0, mdd=r["max_drawdown"] or 0,
                        tw=r["top_weight"] or 0, why="; ".join(r["reasons"])))
    html.append("</table>")
    open("dashboard.html", "w").write("\n".join(html))
    print("\nwrote dashboard.html")

    if args.json:
        json.dump({"fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "api": API, "results": raw}, open(args.json, "w"), indent=1)
        print("wrote", args.json)


if __name__ == "__main__":
    sys.exit(main())
