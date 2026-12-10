"""
Synthetic parcel tracking data for the Nordhaven Home delivery SLA dashboard.

Each row is one parcel shipped by ground service from one of four warehouses:
label creation time, carrier pickup scan (only the main warehouse gets pickup
scans), delivery time, destination state and service. Delivery norms in
business days come from the distance between the warehouse and the state.
Transit times are drawn around the norm, worse for the West 3PL, for long
distances and during the November peak. No real company data is used.

Usage: python generate_data.py <output_folder>
"""
import csv
import math
import os
import random
import sys
from datetime import date, datetime, time, timedelta

random.seed(11)
OUT = sys.argv[1] if len(sys.argv) > 1 else "data"
os.makedirs(OUT, exist_ok=True)

# state: name, population (M), centroid lat, lon, tile col, tile row
S = {
    "AK": ("Alaska", 0.7, 64.0, -150.0, 0, 0), "ME": ("Maine", 1.4, 45.3, -69.2, 11, 0),
    "VT": ("Vermont", 0.6, 44.0, -72.7, 10, 1), "NH": ("New Hampshire", 1.4, 43.7, -71.6, 11, 1),
    "WA": ("Washington", 7.8, 47.4, -120.5, 1, 2), "ID": ("Idaho", 1.9, 44.2, -114.6, 2, 2), "MT": ("Montana", 1.1, 47.0, -109.6, 3, 2),
    "ND": ("North Dakota", 0.8, 47.5, -100.5, 4, 2), "MN": ("Minnesota", 5.7, 46.3, -94.3, 5, 2), "IL": ("Illinois", 12.5, 40.0, -89.2, 6, 2),
    "WI": ("Wisconsin", 5.9, 44.6, -89.9, 7, 2), "MI": ("Michigan", 10.0, 44.3, -85.4, 8, 2), "NY": ("New York", 19.6, 42.9, -75.5, 9, 2),
    "RI": ("Rhode Island", 1.1, 41.7, -71.5, 10, 2), "MA": ("Massachusetts", 7.0, 42.3, -71.8, 11, 2),
    "OR": ("Oregon", 4.2, 43.9, -120.6, 1, 3), "NV": ("Nevada", 3.2, 39.3, -116.6, 2, 3), "WY": ("Wyoming", 0.6, 43.0, -107.5, 3, 3),
    "SD": ("South Dakota", 0.9, 44.4, -100.2, 4, 3), "IA": ("Iowa", 3.2, 42.1, -93.5, 5, 3), "IN": ("Indiana", 6.8, 39.9, -86.3, 6, 3),
    "OH": ("Ohio", 11.8, 40.3, -82.8, 7, 3), "PA": ("Pennsylvania", 13.0, 40.9, -77.8, 8, 3), "NJ": ("New Jersey", 9.3, 40.2, -74.7, 9, 3),
    "CT": ("Connecticut", 3.6, 41.6, -72.7, 10, 3),
    "CA": ("California", 39.0, 37.2, -119.4, 1, 4), "UT": ("Utah", 3.4, 39.3, -111.7, 2, 4), "CO": ("Colorado", 5.9, 39.0, -105.5, 3, 4),
    "NE": ("Nebraska", 2.0, 41.5, -99.8, 4, 4), "MO": ("Missouri", 6.2, 38.4, -92.5, 5, 4), "KY": ("Kentucky", 4.5, 37.5, -85.3, 6, 4),
    "WV": ("West Virginia", 1.8, 38.6, -80.6, 7, 4), "VA": ("Virginia", 8.7, 37.5, -78.9, 8, 4), "MD": ("Maryland", 6.2, 39.0, -76.8, 9, 4),
    "DE": ("Delaware", 1.0, 39.0, -75.5, 10, 4),
    "AZ": ("Arizona", 7.4, 34.3, -111.7, 2, 5), "NM": ("New Mexico", 2.1, 34.4, -106.1, 3, 5), "KS": ("Kansas", 2.9, 38.5, -98.4, 4, 5),
    "AR": ("Arkansas", 3.0, 34.9, -92.4, 5, 5), "TN": ("Tennessee", 7.1, 35.9, -86.4, 6, 5), "NC": ("North Carolina", 10.8, 35.6, -79.4, 7, 5),
    "SC": ("South Carolina", 5.3, 33.9, -80.9, 8, 5), "DC": ("District of Columbia", 0.7, 38.9, -77.0, 9, 5),
    "OK": ("Oklahoma", 4.0, 35.6, -97.5, 4, 6), "LA": ("Louisiana", 4.6, 31.1, -92.0, 5, 6), "MS": ("Mississippi", 2.9, 32.7, -89.7, 6, 6),
    "AL": ("Alabama", 5.1, 32.8, -86.8, 7, 6), "GA": ("Georgia", 11.0, 32.7, -83.4, 8, 6),
    "HI": ("Hawaii", 1.4, 20.8, -156.3, 0, 7), "TX": ("Texas", 30.0, 31.5, -99.3, 4, 7), "FL": ("Florida", 22.6, 28.6, -82.4, 9, 7),
}
REGION = {
    "Northeast": "ME VT NH MA RI CT NY NJ PA", "Midwest": "OH IN IL MI WI MN IA MO ND SD NE KS",
    "South": "DE MD DC VA WV KY TN NC SC GA FL AL MS AR LA OK TX", "West": "WA OR CA NV ID MT WY UT CO AZ NM AK HI",
}
reg = {s: r for r, ss in REGION.items() for s in ss.split()}

WH = {  # name: (origin state, lat, lon, pickup scan available, share)
    "Main warehouse (FL)": ("FL", 25.8, -80.3, True, 0.58),
    "Returns hub (FL)": ("FL", 25.9, -80.2, False, 0.14),
    "East 3PL (NJ)": ("NJ", 40.5, -74.4, False, 0.19),
    "West 3PL (CA)": ("CA", 34.0, -118.0, False, 0.09),
}


def miles(a, b, c, d):
    r = 3959
    p1, p2 = math.radians(a), math.radians(c)
    dp, dl = math.radians(c - a), math.radians(d - b)
    h = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(h))


def norm_days(w, st):
    if st in ("AK", "HI"):
        return 5
    _, la, lo, _, _ = WH[w]
    m = miles(la, lo, S[st][2], S[st][3])
    return 1 if m < 250 else 2 if m < 600 else 3 if m < 1000 else 4 if m < 1700 else 5


norms = [{"State": s, "Warehouse": w, "NormDays": norm_days(w, s)} for s in S for w in WH]
NORM = {(r["State"], r["Warehouse"]): r["NormDays"] for r in norms}

# ---------------------------------------------------------------- warehouse choice depends on destination region
def pick_wh(st):
    r = reg[st]
    weights = {"Main warehouse (FL)": 0.58, "Returns hub (FL)": 0.14, "East 3PL (NJ)": 0.05, "West 3PL (CA)": 0.02}
    if r == "Northeast":
        weights["East 3PL (NJ)"] = 0.55
    if r == "Midwest":
        weights["East 3PL (NJ)"] = 0.22
    if r == "West":
        weights["West 3PL (CA)"] = 0.55
    ks = list(weights)
    return random.choices(ks, [weights[k] for k in ks])[0]


states = list(S)
weights = [S[s][1] * (0.08 if s in ("AK", "HI") else 1) for s in states]
START, END = date(2026, 6, 1), date(2026, 12, 8)
ASOF = datetime(2026, 12, 8, 18, 0)


def next_workday(d):
    d += timedelta(days=1)
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def add_workdays(d, n, allow_sat):
    while n > 0:
        d += timedelta(days=1)
        if d.weekday() < 5 or (allow_sat and d.weekday() == 5 and n == 1):
            n -= 1
    return d


rows, tn = [], 0
d = START
while d <= END:
    wd = d.weekday()
    base = 92 if wd < 5 else (14 if wd == 5 else 4)
    if date(2026, 11, 23) <= d <= date(2026, 12, 4):
        base = int(base * 1.7)                                    # Black Friday / Cyber Monday peak
    n = max(0, int(random.gauss(base, base * 0.12)))
    for _ in range(n):
        st = random.choices(states, weights)[0]
        w = pick_wh(st)
        # label time: business hours, more in the afternoon
        hh = min(19.9, max(7.0, random.gauss(13.0, 2.6)))
        lab = datetime.combine(d, time(int(hh), int((hh % 1) * 60), random.randint(0, 59)))
        cut = datetime.combine(d, time(16, 30))
        # real pickup moment
        if wd >= 5:
            pd = next_workday(d)
        elif lab <= cut:
            pd = d
        else:
            pd = next_workday(d)
        if random.random() < 0.006:
            pd = next_workday(pd)                                  # missed pickup
        pick = datetime.combine(pd, time(16, random.randint(32, 58)))
        scan = pick if (WH[w][3] and random.random() < 0.97) else None
        # transit in business days around the norm
        nd = NORM[(st, w)]
        late_bias = 0.0
        if w == "West 3PL (CA)":
            late_bias += 0.07
        if nd >= 4:
            late_bias += 0.04
        if date(2026, 11, 20) <= d <= date(2026, 12, 6):
            late_bias += 0.11
        r = random.random()
        p_early, p_plus1, p_plus2, p_plus3 = 0.16, 0.075 + late_bias, 0.022 + late_bias / 3, 0.008 + late_bias / 6
        if r < p_early and nd > 1:
            t = nd - 1
        elif r < p_early + p_plus3:
            t = nd + 3
        elif r < p_early + p_plus3 + p_plus2:
            t = nd + 2
        elif r < p_early + p_plus3 + p_plus2 + p_plus1:
            t = nd + 1
        else:
            t = nd
        dd = add_workdays(pd, t, allow_sat=random.random() < 0.25)
        dlv = datetime.combine(dd, time(random.randint(9, 19), random.randint(0, 59)))
        if dlv > ASOF:
            dlv = None
        if pick > ASOF:
            scan = None
        tn += 1
        rows.append({
            "TrackingNumber": f"1Z9NH{random.randint(100, 999)}03{tn:08d}",
            "Warehouse": w, "Service": random.choices(["Ground", "Ground Saver", "3 Day Select", "2nd Day Air"], [0.965, 0.02, 0.01, 0.005])[0],
            "DestState": st,
            "LabelCreated": lab.strftime("%Y-%m-%d %H:%M:%S"),
            "PickupScan": scan.strftime("%Y-%m-%d %H:%M:%S") if scan else "",
            "Delivered": dlv.strftime("%Y-%m-%d %H:%M:%S") if dlv else "",
            "LabelDate": lab.date().isoformat(),
            "WeightLb": round(max(0.6, random.gauss(4.2, 1.8)), 1),
        })
    d += timedelta(days=1)

state_rows = [{"State": s, "StateName": v[0], "Region": reg[s], "TileCol": v[4], "TileRow": v[5]} for s, v in S.items()]
wh_rows = [{"Warehouse": w, "OriginState": v[0], "PickupScan": "Yes" if v[3] else "No", "WarehouseSort": i + 1}
           for i, (w, v) in enumerate(WH.items())]


def write(fn, rs):
    with open(os.path.join(OUT, fn), "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rs[0].keys()))
        wr.writeheader(); wr.writerows(rs)
    print(fn, len(rs))


write("Parcels.csv", rows)
write("Dim_State.csv", state_rows)
write("Dim_Warehouse.csv", wh_rows)
write("Delivery_Norms.csv", norms)
