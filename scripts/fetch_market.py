#!/usr/bin/env python3
"""Build data/market.json from free, keyless public quote endpoints.

Primary source is CNBC's public quote service (one request for every symbol).
Any index CNBC does not return falls back to Yahoo Finance's chart endpoint,
one request per symbol. Stooq was the original source but removed its CSV
endpoint in mid-2026. No API key, no login. Crypto is handled live,
client-side, by CoinGecko (not here).
"""

import json
import os
import sys
import time
from datetime import datetime, timezone

import requests

# ── Config (edit freely) ────────────────────────────────────────────────────
# Each country: code, name, flag, and a list of
# (site_symbol, label, currency, cnbc_symbol, yahoo_symbol). site_symbol is the
# stable id written to the JSON; a None source symbol means "skip that source".
# The FIRST index is the headline shown collapsed; the rest appear on drill-down.
COUNTRIES = [
    {"code": "US", "name": "USA", "flag": "🇺🇸", "indices": [
        ("^spx", "S&P 500", "USD", ".SPX", "^GSPC"), ("^dji", "Dow Jones", "USD", ".DJI", "^DJI"), ("^ndq", "Nasdaq", "USD", ".IXIC", "^IXIC"),
    ]},
    {"code": "JP", "name": "JAPAN", "flag": "🇯🇵", "indices": [
        ("^nkx", "Nikkei 225", "JPY", ".N225", "^N225"),
    ]},
    {"code": "IN", "name": "INDIA", "flag": "🇮🇳", "indices": [
        ("^snx", "SENSEX", "INR", None, "^BSESN"),
        ("^nsei", "NIFTY 50", "INR", ".NSEI", "^NSEI"),
    ]},
    {"code": "RU", "name": "RUSSIA", "flag": "🇷🇺", "indices": [
        ("^moex", "MOEX", "RUB", None, "IMOEX.ME"), ("^rts", "RTS", "USD", None, "RTSI.ME"),
    ]},
    {"code": "CN", "name": "CHINA", "flag": "🇨🇳", "indices": [
        ("^shc", "Shanghai", "CNY", ".SSEC", "000001.SS"), ("^hsi", "Hang Seng", "HKD", ".HSI", "^HSI"),
    ]},
    {"code": "UK", "name": "LONDON", "flag": "🇬🇧", "indices": [
        ("^ukx", "FTSE 100", "GBP", ".FTSE", "^FTSE"), ("^ftm", "FTSE 250", "GBP", ".FTMC", "^FTMC"),
    ]},
]

REQUEST_TIMEOUT = 12
BACKOFF = [5, 15, 30]   # retry waits if the request fails
USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
CNBC_URL = ("https://quote.cnbc.com/quote-html-webservice/restQuote/symbolType/symbol"
            "?symbols={}&requestMethod=itv&noform=1&partnerId=2&fund=1&exthrs=1&output=json")
YAHOO_URL = "https://query1.finance.yahoo.com/v8/finance/chart/{}?range=5d&interval=1d"

OUT_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "market.json")


def get_with_retry(url):
    last_exc = None
    for attempt in range(len(BACKOFF) + 1):
        try:
            r = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=REQUEST_TIMEOUT)
            r.raise_for_status()
            return r
        except requests.HTTPError as exc:
            if exc.response is not None and 400 <= exc.response.status_code < 500:
                raise  # blocked or rate-limited: retrying will not help
            last_exc = exc
        except Exception as exc:
            last_exc = exc
            if attempt < len(BACKOFF):
                time.sleep(BACKOFF[attempt])
    raise last_exc


def to_num(v):
    try:
        return float(str(v).replace(",", "").replace("%", ""))
    except (TypeError, ValueError):
        return None


def fetch_cnbc(symbols):
    """One request for all CNBC symbols -> {cnbc_symbol: {close, prev}}."""
    if not symbols:
        return {}
    r = get_with_retry(CNBC_URL.format("|".join(symbols)))
    quotes = r.json().get("FormattedQuoteResult", {}).get("FormattedQuote", [])
    out = {}
    for q in quotes:
        close, prev = to_num(q.get("last")), to_num(q.get("previous_day_closing"))
        if close and prev:
            out[q.get("symbol")] = {"close": close, "prev": prev}
    return out


def fetch_yahoo(symbol):
    """One Yahoo chart request -> {close, prev} or None."""
    try:
        r = get_with_retry(YAHOO_URL.format(requests.utils.quote(symbol, safe="")))
        res = r.json()["chart"]["result"][0]
        close = res["meta"].get("regularMarketPrice")
        closes = [c for c in res["indicators"]["quote"][0]["close"] if c is not None]
        if close and len(closes) >= 2:
            return {"close": float(close), "prev": float(closes[-2])}
    except Exception as exc:
        print("[WARN] Yahoo {} failed: {}".format(symbol, exc), file=sys.stderr)
    return None


def main():
    entries = [e for c in COUNTRIES for e in c["indices"]]
    try:
        cnbc = fetch_cnbc([e[3] for e in entries if e[3]])
    except Exception as exc:
        print("[WARN] CNBC fetch failed: {}".format(exc), file=sys.stderr)
        cnbc = {}
    print("[cnbc] {}/{} quotes".format(len(cnbc), len(entries)))

    quotes = {}
    for symbol, label, currency, cnbc_sym, yahoo_sym in entries:
        q = cnbc.get(cnbc_sym) if cnbc_sym else None
        if not q and yahoo_sym:
            q = fetch_yahoo(yahoo_sym)
            if q:
                print("[yahoo] {} ok".format(label))
        if q:
            quotes[symbol] = q

    out_countries = []
    total = 0
    for c in COUNTRIES:
        indices = []
        for symbol, label, currency, _cnbc, _yahoo in c["indices"]:
            q = quotes.get(symbol)
            if not q or not q["prev"]:
                print("[WARN] {} ({}) missing".format(label, symbol), file=sys.stderr)
                continue
            change_pct = (q["close"] - q["prev"]) / q["prev"] * 100
            indices.append({
                "symbol": symbol,
                "name": label,
                "price": round(q["close"], 2),
                "change_pct": round(change_pct, 2),
                "currency": currency,
            })
        if indices:
            out_countries.append({
                "code": c["code"], "name": c["name"], "flag": c["flag"], "indices": indices,
            })
            total += len(indices)
            print("[{}] {} indices".format(c["name"], len(indices)))

    if not out_countries:
        print("[ERROR] no market data produced; keeping previous feed", file=sys.stderr)
        sys.exit(1)

    payload = {
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "countries": out_countries,
    }
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("Wrote {} countries / {} indices to {}".format(
        len(out_countries), total, os.path.normpath(OUT_PATH)))


if __name__ == "__main__":
    main()
