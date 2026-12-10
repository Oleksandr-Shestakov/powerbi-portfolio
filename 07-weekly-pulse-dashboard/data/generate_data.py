"""
Synthetic weekly KPI data for the Nordhaven Home executive weekly pulse.

Weekly sales, units and orders per US channel come from the synthetic order
data of the Sales & Returns project (same fictional company). Everything a
weekly management report adds on top is simulated around it: plan (last year
x growth target), advertising spend and attributed sales, sessions and
conversion, Shopify paid-media sources (platform vs pixel attribution) and
earned/retention revenue. No real company data is used.

Usage: python generate_data.py <sales_returns_csv_folder> <output_folder>
(the first argument is the data folder of project 03, 03-sales-returns-dashboard/data)
"""
import csv
import math
import os
import random
import sys
from collections import defaultdict
from datetime import date, timedelta

random.seed(21)
SRC = sys.argv[1] if len(sys.argv) > 1 else "../03-sales-returns-dashboard/data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data"
os.makedirs(OUT, exist_ok=True)


def rd(fn):
    with open(os.path.join(SRC, fn), encoding="utf-8") as f:
        yield from csv.DictReader(f)


def wk(s):
    d = date.fromisoformat(s[:10])
    y, w, _ = d.isocalendar()
    return (y, w)


S = defaultdict(lambda: defaultdict(float))     # (y,w,channel) -> metric
orders = defaultdict(set)
for r in rd("01_Orders_Shopify.csv"):
    k = wk(r["dateTime"]) + ("Shopify",)
    S[k]["sales"] += float(r["netSales"]); S[k]["units"] += float(r["qtySold"]); orders[k].add(r["orderId"])
for r in rd("Amazon_US_Orders.csv"):
    k = wk(r["date/time"]) + ("Amazon",)
    S[k]["sales"] += float(r["product sales"]); S[k]["units"] += float(r["quantity"]); orders[k].add(r["order id"])
for r in rd("01_Wayfair_Sales.csv"):
    k = wk(r["PO Date"]) + ("Wayfair",)
    S[k]["sales"] += float(r["Sales"]); S[k]["units"] += float(r["Quantity"]); orders[k].add(r["PO Number"])
for k in S:
    S[k]["orders"] = len(orders[k])

# ---------------------------------------------------------------- week dimension 2023-W01 .. 2026-W48
weeks = []
d = date.fromisocalendar(2023, 1, 1)
while d <= date.fromisocalendar(2026, 48, 1):
    y, w, _ = d.isocalendar()
    weeks.append((y, w, d))
    d += timedelta(days=7)
IDX = {(y, w): i for i, (y, w, _) in enumerate(weeks)}
CH = ["Amazon", "Shopify", "Wayfair"]
GROWTH = {"Amazon": 1.05, "Shopify": 1.12, "Wayfair": 1.15}
ROAS = {"Amazon": 7.2, "Shopify": 4.1, "Wayfair": 10.5}
CR = {"Amazon": 0.014, "Shopify": 0.019}


def bfcm(y, w):
    return w in (47, 48)


fact, ppc, earned = [], [], []
for y, w, d in weeks:
    for ch in CH:
        k = (y, w, ch)
        s = S[k]["sales"]
        if s <= 0:
            continue
        # plan: last year's same ISO week (3-week smoothed) x growth target
        plan = 0.0
        if (y - 1, w) in IDX:
            i = IDX[(y - 1, w)]
            ly = [S[(weeks[j][0], weeks[j][1], ch)]["sales"] for j in (i - 1, i, i + 1) if 0 <= j < len(weeks)]
            plan = round(sum(ly) / len(ly) * GROWTH[ch] * random.uniform(0.98, 1.02), 2)
        roas = ROAS[ch] * random.uniform(0.85, 1.15) * (0.92 if bfcm(y, w) else 1.0)
        if ch == "Shopify" and y == 2026 and w >= 40:
            roas *= 0.88                                  # Shopify efficiency slips in Q4 2026
        spend = s / roas
        attr = (s * random.uniform(0.58, 0.68)) if ch == "Amazon" else (s * random.uniform(0.72, 0.85) if ch == "Shopify" else s * 0.5)
        sessions = 0
        if ch in CR:
            cr = CR[ch] * random.uniform(0.9, 1.1) * (1.25 if bfcm(y, w) else 1.0)
            sessions = int(S[k]["orders"] / cr)
        fact.append({"WeekStart": d.isoformat(), "Channel": ch, "Sales": round(s, 2), "Units": int(S[k]["units"]),
                     "Orders": S[k]["orders"], "Sessions": sessions, "AdSpend": round(spend, 2),
                     "AttributedSales": round(attr, 2), "Plan": plan})
        if ch == "Shopify":
            share = {"Google": 0.36 + 0.06 * (y - 2024) / 2, "Meta": 0.60 - 0.06 * (y - 2024) / 2, "Microsoft": 0.04}
            plat = {"Google": 3.4, "Meta": 2.5, "Microsoft": 2.9}
            pix = {"Google": 1.18, "Meta": 0.92, "Microsoft": 1.25}
            for src in share:
                sp = spend * share[src] * random.uniform(0.9, 1.1)
                ps = sp * plat[src] * random.uniform(0.85, 1.15)
                px = ps * pix[src] * random.uniform(0.9, 1.1)
                ppc.append({"WeekStart": d.isoformat(), "Source": src, "Spend": round(sp, 2), "PlatformSales": round(ps, 2),
                            "PixelSales": round(px, 2), "PixelOrders": int(px / random.uniform(175, 205)),
                            "NewCustomerShare": round(random.uniform(0.58, 0.70), 3)})
            for typ, sh in (("Email flows", 0.11), ("Email campaigns", 0.12 if bfcm(y, w) else 0.06),
                            ("SEO organic", 0.04), ("Influencers", 0.05)):
                earned.append({"WeekStart": d.isoformat(), "Type": typ, "Sales": round(s * sh * random.uniform(0.85, 1.15), 2)})

week_rows = []
for i, (y, w, d) in enumerate(weeks):
    thu = d + timedelta(days=3)
    week_rows.append({"WeekStart": d.isoformat(), "ISOYear": y, "ISOWeek": w, "WeekIndex": i,
                      "LYWeekIndex": IDX.get((y - 1, w), -1), "WeekLabel": f"W{w:02d} '{str(y)[2:]}",
                      "WeekTitle": f"W{w:02d} {y} · {d:%b} {d.day} – {(d + timedelta(days=6)):%b} {(d + timedelta(days=6)).day}",
                      "MonthNo": thu.month, "WeekEnd": (d + timedelta(days=6)).isoformat()})
chan_rows = [{"Channel": c, "ChannelSort": i + 1, "ContributionRate": r, "ROASTarget": t, "PlanGrowth": GROWTH[c]}
             for i, (c, r, t) in enumerate([("Amazon", 0.37, 6.5), ("Shopify", 0.62, 3.8), ("Wayfair", 0.50, 9.0)])]


def write(fn, rows):
    with open(os.path.join(OUT, fn), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader(); wr.writerows(rows)
    print(fn, len(rows))


write("Weekly_Channel.csv", fact)
write("Weekly_PPC.csv", ppc)
write("Weekly_Earned.csv", earned)
write("Dim_Week.csv", week_rows)
write("Dim_Channel.csv", chan_rows)
