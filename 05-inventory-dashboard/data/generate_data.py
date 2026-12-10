"""
Synthetic inventory data for the Nordhaven Home inventory dashboard.

Monthly unit sales per SKU are taken from the synthetic order data of the
Sales & Returns project (same fictional company). Stock is simulated month by
month with a simple reorder policy: containers arrive with a 3-month lead time,
buyers order to a target cover per velocity class, and some collections are
over-ordered (optimistic forecasts) while some fast sellers suffer container
delays. Month-end stock is then split across five locations.
No real company data is used.

Usage: python generate_data.py <sales_returns_csv_folder> <output_folder>
"""
import csv
import os
import random
import sys
from collections import defaultdict
from datetime import date

random.seed(7)
SRC = sys.argv[1] if len(sys.argv) > 1 else "../03-sales-returns-dashboard/data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data"
os.makedirs(OUT, exist_ok=True)

MONTHS = [(y, mo) for y in range(2023, 2027) for mo in range(1, 13)][:47]   # 2023-01 .. 2026-11
FUT = [(2026, 12), (2027, 1), (2027, 2), (2027, 3)]
ALLM = MONTHS + FUT
IDX = {m: i for i, m in enumerate(ALLM)}
LAST = len(MONTHS) - 1
LEAD = 3


def rd(fn):
    with open(os.path.join(SRC, fn), encoding="utf-8") as f:
        yield from csv.DictReader(f)


def ym(s):
    return (int(s[:4]), int(s[5:7]))


# ---------------------------------------------------------------- catalogue
cat = {r["sku"]: r for r in rd("Mappings_new.csv")}
SKUS = sorted(cat)

# ---------------------------------------------------------------- sales and returns per SKU and month
sales = defaultdict(lambda: [0] * len(ALLM))
amz = defaultdict(lambda: [0] * len(ALLM))
rets = defaultdict(lambda: [0] * len(ALLM))


def add(d, sku, s, q):
    m = ym(s)
    if m in IDX and IDX[m] <= LAST and sku in cat:
        d[sku][IDX[m]] += q


for r in rd("01_Orders_Shopify.csv"):
    add(sales, r["sku"], r["dateTime"], int(float(r["qtySold"])))
for r in rd("01_Orders_Shopify_CA.csv"):
    add(sales, r["sku"], r["dateTime"], int(float(r["qtySold"])))
for r in rd("Amazon_US_Orders.csv"):
    q = int(float(r["quantity"])); add(sales, r["sku"], r["date/time"], q); add(amz, r["sku"], r["date/time"], q)
for r in rd("Amazon_CA_Orders.csv"):
    q = int(float(r["quantity"])); add(sales, r["sku"], r["date/time"], q); add(amz, r["sku"], r["date/time"], q)
for r in rd("01_Wayfair_Sales.csv"):
    add(sales, r["SKU"], r["PO Date"], int(float(r["Quantity"])))
for r in rd("02_Returns_Shopify.csv"):
    add(rets, r["sku"], r["dateTime"], int(float(r["qtyReturned"])))
for r in rd("Amazon_US_Returns.csv"):
    add(rets, r["sku"], r["date/time"], int(float(r["quantity"])))

# ---------------------------------------------------------------- velocity class (last 12 months) and statuses
last12 = {s: sum(sales[s][LAST - 11:LAST + 1]) for s in SKUS}
tot = sum(last12.values())
cls, cum = {}, 0
for s in sorted(SKUS, key=lambda s: -last12[s]):
    share = cum / tot
    cls[s] = "A" if share < 0.50 else "B" if share < 0.80 else "C" if share < 0.95 else "D"
    cum += last12[s]

launch = {}
for s in SKUS:
    first = next((i for i, v in enumerate(sales[s][:LAST + 1]) if v > 0), 0)
    launch[s] = first if first >= 15 else 0      # first sale after Mar 2024 = new SKU

# discontinued SKUs: slow C/D SKUs in fading collections
fading = {"Softline Print", "Embossed", "Velour"}
cands = [s for s in SKUS if cls[s] in "CD" and cat[s]["collection_Cut"] in fading and launch[s] == 0]
stop = {s: random.randint(26, 41) for s in random.sample(cands, 34)}          # Mar 2025 .. Jun 2026

# ---------------------------------------------------------------- simulation
TARGET = {"A": 2.4, "B": 2.8, "C": 3.4, "D": 3.8}
stock_end = defaultdict(lambda: [0] * len(ALLM))
arrivals = defaultdict(lambda: [0] * len(ALLM))
orders = []          # (order month idx, arrival idx, sku, units)

for s in SKUS:
    c = cat[s]
    box = int(c["unitsInBox"] or 1)
    sl = sales[s]
    st = 0
    onorder = [0] * (len(ALLM) + 6)
    if launch[s] == 0:
        st = int(round(3 * max(1, sum(sl[:3]) / 3)))
    for i in range(len(ALLM)):
        if launch[s] and i == launch[s]:
            first_qty = int(round(6 * max(2, sum(sl[i:i + 3]) / 3)))
            st += first_qty
            orders.append((max(0, i - LEAD), i, s, first_qty))
        st += onorder[i]
        arrivals[s][i] += onorder[i]
        if i > 0 and i <= LAST:
            st += int(round(0.7 * rets[s][i - 1]))
        if i <= LAST:
            st = max(0, st - sl[i])
        stock_end[s][i] = st
        # ---- reorder decision at month end (orders placed up to Nov 2026)
        if i > LAST or (launch[s] and i < launch[s]):
            continue
        if s in stop and i >= stop[s] - 2:
            continue
        f = sum(sl[max(0, i - 2):i + 1]) / 3
        if f <= 0:
            continue
        coll = c["collection_Cut"]
        bias = 1.0
        if coll in fading and i >= 22:
            bias = 1.20 + 0.035 * (i - 22)                     # optimistic plans for fading collections
        if cls[s] in "CD" and i >= 26:
            bias *= 1.15
        tgt = TARGET[cls[s]] * f * bias + LEAD * f
        pipeline = st + sum(onorder[i + 1:i + 1 + LEAD])
        need = tgt - pipeline
        if need < max(box, 0.6 * f):
            continue
        q = int(-(-need // box) * box)
        arr = i + LEAD
        if cls[s] in "AB" and random.random() < (0.30 if cls[s] == "A" else 0.15):
            arr += random.choice([1, 1, 2])                    # container delay on fast sellers
        if arr < len(ALLM):
            onorder[arr] += q
            orders.append((i, arr, s, q))

# ---------------------------------------------------------------- containers
by_arr = defaultdict(list)
for o, a, s, q in orders:
    by_arr[a].append((s, q))
inbound, cid = [], 4100
for a in sorted(by_arr):
    y, mo = ALLM[a]
    items = by_arr[a]
    random.shuffle(items)
    cap, cur, load = 2600, None, 0
    for s, q in items:
        if cur is None or load + q > cap:
            cid += 1
            cur = f"NHC-{cid}"
            day = random.randint(3, 27)
            load = 0
        load += q
        eta = date(y, mo, day)
        status = "Delivered" if eta <= date(2026, 11, 30) else "In transit"
        inbound.append({"Container": cur, "ETA": eta.isoformat(), "SKU": s, "Units": q, "Status": status})

# ---------------------------------------------------------------- location split of month-end stock
LOCS = ["Main warehouse", "Amazon FBA", "3PL West", "Returns hub", "Retail store"]
stock_rows = []
for s in SKUS:
    cost = float(cat[s]["price"])
    for i in range(LAST + 1):
        st = stock_end[s][i]
        if st <= 0:
            continue
        y, mo = ALLM[i]
        rem = st
        parts = {}
        a = amz[s][i]
        if a > 0:
            parts["Amazon FBA"] = min(rem, int(round(a * random.uniform(1.4, 2.2))))
            rem -= parts["Amazon FBA"]
        if cls[s] in "AB" and rem > 0 and launch[s] <= i:
            parts["Retail store"] = min(rem, random.randint(1, 3)); rem -= parts["Retail store"]
        rh = min(rem, int(round(rets[s][i] * random.uniform(0.3, 0.7))))
        if rh > 0:
            parts["Returns hub"] = rh; rem -= rh
        if cls[s] in "AB" and rem > 0:
            w = int(round(rem * random.uniform(0.10, 0.18)))
            if w > 0:
                parts["3PL West"] = w; rem -= w
        parts["Main warehouse"] = rem
        for loc in LOCS:
            u = parts.get(loc, 0)
            if u > 0:
                stock_rows.append({"Month": f"{y}-{mo:02d}-01", "SKU": s, "Location": loc, "Units": u, "Value": round(u * cost, 2)})

sales_rows = [{"Month": f"{ALLM[i][0]}-{ALLM[i][1]:02d}-01", "SKU": s, "Units": sales[s][i]}
              for s in SKUS for i in range(LAST + 1) if sales[s][i] > 0]


def mi(i):
    return i if i is not None else ""


sku_rows = []
for s in SKUS:
    c = cat[s]
    sku_rows.append({"SKU": s, "Collection": c["collection_Cut"], "Product": c["product"], "Color": c["color"],
                     "Size": c["Size Group"], "UnitCost": c["price"], "VelocityClass": cls[s],
                     "NormMonths": 7.5 if cls[s] in "AB" else 6.5,
                     "LaunchMonthIndex": launch[s], "StopMonthIndex": stop.get(s, 999),
                     "Lifecycle": "Discontinued" if s in stop else ("New" if launch[s] > LAST - 12 else "Active")})
loc_rows = [{"Location": l, "LocationType": t, "LocationSort": i + 1} for i, (l, t) in
            enumerate(zip(LOCS, ["Own warehouse", "Marketplace", "Third-party logistics", "Own warehouse", "Store"]))]


def write(fn, rows):
    with open(os.path.join(OUT, fn), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    print(fn, len(rows))


write("Dim_SKU.csv", sku_rows)
write("Dim_Location.csv", loc_rows)
write("Stock.csv", stock_rows)
write("Sales.csv", sales_rows)
write("Inbound.csv", inbound)
