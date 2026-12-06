"""
GSE stock scorecard.

Scores actively traded Ghana Stock Exchange stocks from 0 to 100 on four factors:
  1. Momentum  - price trend over 4 and 12 weeks
  2. Value     - P/E and P/B (lower is better)
  3. Income    - dividend yield
  4. Liquidity - average cedis traded per day
Each factor is a percentile rank within the group; the score is their simple average.

Prices: official GSE daily closes (gse.com.gh) for 3 Dec, 27 Nov, 5 Nov and 10 Sep 2026.
Fundamentals: stockanalysis.com statistics pages (Sep-Dec 2026); some implied from stated ratios.
Run:  python src/scorecard.py   ->  writes data/scorecard_full.json
"""
import json
from pathlib import Path

# ticker: (close 3 Dec, 27 Nov, 5 Nov, 10 Sep, value traded GH¢ on 3 Dec, 27 Nov, 5 Nov, 10 Sep)
PRICES = {
    "MTNGH":  (6.54, 6.54, 6.52, 6.87, 388630.63, 21872936.31, 1828019.99, 821034.72),
    "GCB":    (36.15, 39.93, 41.99, 42.00, 52753.75, 426423.97, 4090603.00, 1713012.00),
    "EGH":    (34.00, 35.00, 36.65, 38.00, 340669.50, 33811907.30, 114587.00, 149492.00),
    "ETI":    (1.18, 1.25, 1.40, 1.71, 191922.80, 80435.62, 117192.52, 95520.85),
    "CAL":    (0.74, 0.73, 0.73, 0.71, 366019.86, 194586.39, 207313.48, 37939.69),
    "SOGEGH": (4.65, 4.60, 4.65, 5.96, 44458.65, 59287.90, 83662.80, 71.28),
    "SCB":    (69.87, 69.87, 69.87, 69.89, 22615.20, 713.90, 132.00, 489.02),
    "TOTAL":  (34.86, 34.80, 34.80, 37.80, 33851.58, 157671.60, 56491.20, 2872.80),
    "GGBL":   (10.60, 10.66, 10.66, 10.70, 1060010.55, 5841.68, 1694.94, 567.10),
    "SIC":    (4.13, 4.49, 4.70, 5.43, 246950.20, 139571.65, 13989.40, 26623.29),
    "KASA":   (1.43, 1.67, 1.83, 1.85, 314521.51, 114946.39, 78469.66, 163767.27),
    "FML":    (12.00, 12.60, 13.95, 14.00, 31956.70, 16297.40, 73628.10, 10063.40),
    "GOIL":   (5.15, 5.70, 5.50, 7.00, 15986.55, 21631.50, 51095.00, 102032.00),
    "ZEN":    (8.33, 9.01, 9.01, 10.00, 73119.59, 1206.00, 25264.04, 43568.05),
    "ACCESS": (16.90, 18.75, 20.79, 23.91, 1690.00, 4350.00, 0.0, 98867.85),
    "EGL":    (8.40, 8.40, 8.47, 7.00, 12860.40, 51416.40, 139104.00, 24040.80),
    "CPC":    (1.58, 1.27, 0.45, 0.20, 105152.16, 140816.21, 13979.25, 0.0),
    "RBGH":   (3.60, 3.60, 4.00, 3.85, 1342.80, 5342.40, 1420.00, 87155.40),
    "UNIL":   (43.00, 43.00, 43.00, 40.00, 6794.00, 2494.00, 2494.00, 25880.00),
}

# ticker: (EPS trailing, book value per share, annual dividend per share, note)
FUNDAMENTALS = {
    "MTNGH": (0.60, 0.82, 0.48, ""),
    "GCB": (9.63, 9.63 * 4.15 / 1.47, 1.00, "BVPS implied"),
    "EGH": (38 / 6.53, 38 / 1.65, 1.21, "EPS/BVPS implied"),
    "ETI": (None, None, 0, "ratios unreliable"),
    "CAL": (0.12, 0.73 / 1.63, 0, "no dividend"),
    "SOGEGH": (4.65 / 16.27, 4.65 / 1.28, 0.24, "implied"),
    "SCB": (4.83, 18.61, 1.67, "dividend differs between sources"),
    "TOTAL": (2.67, 4.01, 3.22, ""),
    "GGBL": (10.66 / 11.66, 10.66 / 3.25, 0.10, "implied"),
    "SIC": (0.48, 4.41, 0.10, ""),
    "KASA": (None, None, 0, "no dividend"),
    "FML": (1.07, 3.45, 0.11, ""),
    "GOIL": (0.25, 2.76, 0.075, ""),
    "ZEN": (4.85, 11.80, 0, "EPS looks anomalous"),
    "ACCESS": (1.21, 13.82, 0.62, ""),
    "EGL": (1.69, 9.20, 0.16, ""),
    "CPC": (None, None, 0, "loss-making history"),
    "RBGH": (None, None, 0, "n/a"),
    "UNIL": (43 / 12.37, 43 / 6.79, 0.60, "implied"),
}


def pct_rank(values, v, higher_better=True):
    """Percentile rank (0-100) of v within values; missing values score 50."""
    vs = [x for x in values if x is not None]
    if v is None or len(vs) < 2:
        return 50.0
    better = sum(1 for x in vs if (x < v if higher_better else x > v))
    ties = sum(1 for x in vs if x == v) - 1
    return (better + 0.5 * ties) / (len(vs) - 1) * 100


def build_rows():
    rows = []
    for t, (p, p1w, p4w, p12w, *vals) in PRICES.items():
        eps, bv, dps, note = FUNDAMENTALS[t]
        rows.append(dict(
            ticker=t, price=p,
            chg_1w_pct=(p / p1w - 1) * 100,
            chg_4w_pct=(p / p4w - 1) * 100,
            chg_12w_pct=(p / p12w - 1) * 100,
            avg_value_ghs=sum(vals) / len(vals),
            pe=p / eps if eps else None,
            pb=p / bv if bv else None,
            div_yield_pct=dps / p * 100 if dps else 0.0,
            note=note,
        ))
    return rows


def score(rows):
    for r in rows:
        r["_mom"] = 0.4 * r["chg_4w_pct"] + 0.6 * r["chg_12w_pct"]
    clean_pe = lambda x: x if (x and x > 2.5) else None  # P/E under 2.5 treated as unreliable
    for r in rows:
        r["momentum"] = pct_rank([x["_mom"] for x in rows], r["_mom"])
        s_pe = pct_rank([clean_pe(x["pe"]) for x in rows], clean_pe(r["pe"]), higher_better=False)
        s_pb = pct_rank([x["pb"] for x in rows], r["pb"], higher_better=False)
        r["value"] = (s_pe + s_pb) / 2
        r["income"] = pct_rank([x["div_yield_pct"] for x in rows], r["div_yield_pct"])
        r["liquidity"] = pct_rank([x["avg_value_ghs"] for x in rows], r["avg_value_ghs"])
        r["score"] = (r["momentum"] + r["value"] + r["income"] + r["liquidity"]) / 4
    rows.sort(key=lambda r: -r["score"])
    out = []
    for i, r in enumerate(rows, 1):
        r.pop("_mom")
        out.append({"rank": i, **{k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}})
    return out


if __name__ == "__main__":
    result = score(build_rows())
    for r in result:
        print(f"{r['rank']:>2} {r['ticker']:7} score {r['score']:5.1f}")
    out = Path(__file__).resolve().parent.parent / "data" / "scorecard_full.json"
    out.write_text(json.dumps(result, indent=1))
    print(f"\nSaved {out}")
