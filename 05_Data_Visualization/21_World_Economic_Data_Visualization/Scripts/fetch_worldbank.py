"""Fetch World Bank indicators into Dataset/raw (API v2, no key required).

Run: python Scripts/fetch_worldbank.py
Outputs:
  Dataset/raw/wb_countries.csv   - country metadata (region, income level)
  Dataset/raw/wb_<code>.csv      - one long-format CSV per indicator
"""
import json
import time
import urllib.request
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "Dataset" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

BASE = "https://api.worldbank.org/v2"
INDICATORS = {
    "NY.GDP.MKTP.CD": "gdp_usd",
    "NY.GDP.MKTP.KD.ZG": "gdp_growth",
    "SP.POP.TOTL": "population",
    "FP.CPI.TOTL.ZG": "inflation",
    "SL.UEM.TOTL.ZS": "unemployment",
}
YEARS = "2000:2024"


def get_json(url: str, retries: int = 3):
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(url, timeout=60) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            print(f"  retry {attempt + 1} after error: {e}")
            time.sleep(3)
    raise RuntimeError(f"failed after {retries} tries: {url}")


def main() -> None:
    # 1. country metadata - real countries have a non-empty region.id
    meta = get_json(f"{BASE}/country?format=json&per_page=400")
    rows = []
    for c in meta[1]:
        rows.append({
            "iso3": c["id"], "name": c["name"],
            "region": c["region"]["value"], "region_id": c["region"]["id"],
            "income": c["incomeLevel"]["value"], "capital": c["capitalCity"],
        })
    import csv
    with open(RAW / "wb_countries.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"wb_countries.csv: {len(rows)} entries")

    # 2. indicators
    for code, name in INDICATORS.items():
        url = (f"{BASE}/country/all/indicator/{code}?date={YEARS}"
               f"&format=json&per_page=20000")
        data = get_json(url)
        payload = data[1] or []
        out = []
        for r in payload:
            out.append({
                "iso3": r["country"]["id"], "country": r["country"]["value"],
                "indicator": code, "year": int(r["date"]),
                "value": r["value"],
            })
        with open(RAW / f"wb_{name}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
            w.writeheader()
            w.writerows(out)
        non_null = sum(1 for r in out if r["value"] is not None)
        print(f"wb_{name}.csv: {len(out)} rows ({non_null} with values)")
        time.sleep(1)


if __name__ == "__main__":
    main()
