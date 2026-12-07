"""
Synthetic data generator for the Sales & Returns portfolio dashboard.

Creates a fictional DTC home-textile brand ("Nordhaven Home") that sells
furniture covers on its own Shopify store, Amazon and Wayfair (US + a small
Canadian business that is being wound down).

The tables reproduce the structure of the production data model (same
table and column names), so the original Power BI report and its DAX
measures work unchanged. No real records are used: every order, SKU,
price and amount is generated randomly from the parameters below.
"""
import csv
import json
import math
import os
import random
import sys
from datetime import date, timedelta

SEED = 2027
random.seed(SEED)

OUT = sys.argv[1] if len(sys.argv) > 1 else "synthetic_data"
SCHEMA = json.load(open(sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema.json"), encoding="utf-8"))
os.makedirs(OUT, exist_ok=True)

START = date(2023, 1, 1)
END = date(2026, 11, 30)

# ----------------------------------------------------------------------------
# 1. Product catalogue
# ----------------------------------------------------------------------------
# collection: (share of demand, price multiplier, return-rate multiplier, trend per year)
COLLECTIONS = {
    "Softline":        (0.46, 1.00, 1.00, 0.04),
    "Softline Print":  (0.12, 1.05, 1.35, 0.10),
    "Ribbed Classic":  (0.11, 1.15, 0.85, 0.02),
    "Velour":          (0.08, 1.30, 0.90, 0.12),
    "Pure Cotton":     (0.06, 1.25, 0.75, -0.06),
    "Jacquard Relief": (0.06, 1.35, 1.10, 0.00),
    "Embossed":        (0.04, 1.20, 0.70, -0.15),
    "Accessories":     (0.05, 0.45, 0.60, 0.30),
    "Linen Blend":     (0.02, 1.40, 1.25, 0.60),
}
# product: (base price $, demand weight, return multiplier, units in box)
PRODUCTS = {
    "Sofa Cover":        (139, 0.34, 1.00, 4),
    "Corner Sofa Cover": (189, 0.14, 1.30, 2),
    "Loveseat Cover":    (119, 0.12, 0.95, 4),
    "Armchair Cover":    (89,  0.16, 0.90, 6),
    "Recliner Cover":    (99,  0.09, 1.20, 6),
    "Ottoman Cover":     (49,  0.07, 0.70, 10),
    "Cushion Cover Set": (39,  0.08, 0.55, 12),
}
ACCESSORY_PRODUCTS = {
    "Throw Blanket":   (59, 0.5, 0.5, 8),
    "Furniture Protector": (35, 0.5, 0.6, 12),
}
COLORS = ["Sand", "Graphite", "Ivory", "Sage", "Navy", "Terracotta", "Stone", "Charcoal", "Blush", "Olive"]
SIZES = ["S", "M", "L", "XL"]

skus = []
n = 1000
for coll, (share, pmult, rmult, trend) in COLLECTIONS.items():
    prods = ACCESSORY_PRODUCTS if coll == "Accessories" else PRODUCTS
    colors = random.sample(COLORS, k=random.randint(4, 7))
    for prod, (base, pw, prm, upb) in prods.items():
        for color in colors:
            sizes = SIZES if prod in ("Sofa Cover", "Corner Sofa Cover", "Armchair Cover") else ["U"]
            for size in sizes:
                n += 1
                size_mult = {"S": 0.85, "M": 1.0, "L": 1.15, "XL": 1.3, "U": 1.0}[size]
                price = round(base * pmult * size_mult) - 0.01
                popularity = random.lognormvariate(0, 0.8)
                skus.append({
                    "sku": f"NH-{n:05d}",
                    "collection": coll,
                    "product": prod,
                    "color": color,
                    "size": size,
                    "price": price,
                    "cogs": round(price * random.uniform(0.24, 0.32), 2),
                    "freight": round(price * random.uniform(0.05, 0.09), 2),
                    "weight": share * pw * popularity / len(colors) / len(sizes),
                    "ret_mult": rmult * prm * random.uniform(0.8, 1.25),
                    "trend": trend,
                    "upb": upb,
                })

# ----------------------------------------------------------------------------
# 2. Channels and demand curve
# ----------------------------------------------------------------------------
SEASON = {1: 1.00, 2: 0.95, 3: 1.05, 4: 0.97, 5: 0.98, 6: 0.88, 7: 0.95,
          8: 1.00, 9: 0.95, 10: 1.05, 11: 1.30, 12: 1.15}

# channel: (orders/day at start, yearly growth, base return rate, avg lines/order, discount share)
CHANNELS = {
    ("Shopify", "US"): (30, 0.13, 0.095, 1.35, 0.10),
    ("Amazon", "US"):  (36, -0.03, 0.19, 1.15, 0.00),
    ("Wayfair", "US"): (4,  0.55, 0.11, 1.10, 0.00),
    ("Shopify", "CA"): (5,  -0.20, 0.14, 1.25, 0.08),
    ("Amazon", "CA"):  (5,  -0.25, 0.30, 1.10, 0.00),
}
CA_STOP = date(2026, 6, 30)   # Canadian business wound down mid-2026


def daily_orders(ch, d):
    base, growth, *_ = CHANNELS[ch]
    years = (d - START).days / 365.25
    lam = base * (1 + growth) ** years * SEASON[d.month]
    if d.weekday() >= 5:
        lam *= 1.12
    # Black Friday / Cyber Monday spike
    if d.month == 11 and 20 <= d.day <= 30:
        lam *= 1.2
    return lam


def poisson(lam):
    if lam > 30:
        return max(0, int(random.gauss(lam, math.sqrt(lam))))
    L, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= random.random()
        if p < L:
            return k
        k += 1


def pick_sku(d):
    years = (d - START).days / 365.25
    weights = [s["weight"] * (1 + s["trend"]) ** years for s in skus]
    return random.choices(skus, weights=weights, k=1)[0]


# cache weights per month for speed
_month_cache = {}


def sku_sampler(d):
    key = (d.year, d.month)
    if key not in _month_cache:
        years = (date(d.year, d.month, 15) - START).days / 365.25
        _month_cache[key] = [s["weight"] * (1 + s["trend"]) ** years for s in skus]
    return random.choices(skus, weights=_month_cache[key], k=1)[0]


# ----------------------------------------------------------------------------
# 3. Generate orders
# ----------------------------------------------------------------------------
rows = {t: [] for t in [
    "0_ID_Shopify", "01_Orders_Shopify", "02_Returns_Shopify",
    "0_ID_Shopify_CA", "01_Orders_Shopify_CA", "02_Returns_Shopify_CA",
    "ID_Amazon_US", "Amazon_US_Orders", "Amazon_US_Returns",
    "ID_Amzon_CA", "Amazon_CA_Orders", "Amazon_CA_Returns",
    "00_Wayfair_ID", "01_Wayfair_Sales", "02_Wayfair Returns",
]}
CAD_RATE = {y: r for y, r in [(2023, 0.741), (2024, 0.730), (2025, 0.716), (2026, 0.727)]}
order_seq = 5_100_000
line_seq = 1
settlement = 18_000_000

d = START
while d <= END:
    ds = d.isoformat()
    for ch, (_, _, base_ror, lines_avg, disc_share) in CHANNELS.items():
        mkt, country = ch
        if country == "CA" and d > CA_STOP:
            continue
        for _ in range(poisson(daily_orders(ch, d))):
            order_seq += 1
            n_lines = 1 + (random.random() < (lines_avg - 1))
            if mkt == "Shopify":
                oid = str(order_seq)
                id_table = "0_ID_Shopify" if country == "US" else "0_ID_Shopify_CA"
                rows[id_table].append({
                    "id": order_seq, "orderId": oid, "orderName": f"#NH{order_seq}",
                    "shippingRegion": random.choice(["West", "Midwest", "South", "Northeast"]) if country == "US"
                    else random.choice(["ON", "BC", "QC", "AB"]),
                    "orderDate": ds, "orderStatus": "fulfilled", "saleChannelId": "online_store",
                    "Marketplace": "Shopify", "Country": country,
                })
            elif mkt == "Amazon":
                oid = f"11{random.randint(1, 9)}-{random.randint(1000000, 9999999)}-{random.randint(1000000, 9999999)}"
                if country == "US":
                    rows["ID_Amazon_US"].append({"date/time2": ds, "order id": oid, "Marketplace": "Amazon", "Country": "US"})
                else:
                    rows["ID_Amzon_CA"].append({"date/time.1.1": ds, "type": "Order", "order id": oid,
                                                "Marketplace": "Amazon", "Country": "CA"})
            else:
                oid = f"CS{order_seq}"
                rows["00_Wayfair_ID"].append({"PO Number": oid, "PO Date": ds, "Country": "US", "Marketplace": "Wayfair"})

            for _l in range(n_lines):
                s = sku_sampler(d)
                qty = random.choices([1, 2, 3, 4], weights=[80, 14, 4, 2])[0]
                if s["product"] in ("Cushion Cover Set", "Ottoman Cover"):
                    qty = random.choices([1, 2, 4], weights=[60, 30, 10])[0]
                gross = round(s["price"] * qty * random.uniform(0.97, 1.0), 2)
                if mkt == "Wayfair":
                    gross = round(gross * 0.62, 2)  # wholesale price
                disc = round(gross * random.uniform(0.1, 0.2), 2) if random.random() < disc_share else 0.0
                cogs = round(s["cogs"] * qty, 2)
                freight = round(s["freight"] * qty, 2)
                p_ret = base_ror * s["ret_mult"]
                if mkt == "Amazon" and s["product"] == "Corner Sofa Cover":
                    p_ret *= 1.25   # fit issues on large covers
                returned = random.random() < min(p_ret, 0.85)
                ret_date = (d + timedelta(days=random.randint(7, 45))).isoformat()
                line_seq += 1
                rate = CAD_RATE[d.year]

                if mkt == "Shopify":
                    base = {
                        "id": line_seq, "orderId": oid, "transactionType": "sale", "dateTime": ds,
                        "sku": s["sku"], "skuClean": s["sku"], "quantity": qty, "grosSales": gross,
                        "discounts": -disc, "netSales": round(gross - disc, 2), "taxes": round((gross - disc) * 0.07, 2),
                        "returns": 0, "shipping": 0, "adjustment": 0,
                        "grossSalesWithDiscount": round(gross - disc, 2), "cogs": cogs, "cogsReturns": 0,
                        "margin": round(gross - disc - cogs, 2), "qtySold": qty, "qtyReturned": 0, "netQty": qty,
                        "Marketplace": "Shopify", "price": cogs, "Freight": freight,
                    }
                    if country == "US":
                        base.update({"Price_COGS": s["cogs"], "Freigh_Price": s["freight"]})
                        rows["01_Orders_Shopify"].append(base)
                    else:
                        cad_gross = round(gross / rate, 2)
                        base.update({"grosSales": cad_gross, "COGS Calculated": cogs,
                                     "Date_Key_Currency_Rate": ds, "Rate": rate, "GrossSales_USD": gross,
                                     "GrossSalesWithDiscountUSD": round(gross - disc, 2),
                                     "shippingRegion": "ON", "Сведено": "yes", "Discount_USD": -disc})
                        rows["01_Orders_Shopify_CA"].append(base)
                    if returned:
                        r = {
                            "id": line_seq, "orderId": oid, "transactionType": "return", "dateTime": ret_date,
                            "sku": s["sku"], "skuClean": s["sku"], "quantity": -qty, "grosSales": 0, "discounts": 0,
                            "netSales": 0, "taxes": 0, "returns": -round(gross - disc, 2), "shipping": 0,
                            "adjustment": 0, "grossSalesWithDiscount": 0, "cogs": 0, "cogsReturns": cogs,
                            "margin": 0, "qtySold": 0, "qtyReturned": qty, "netQty": -qty,
                            "Marketplace": "Shopify", "price": round(cogs * 0.6, 2),
                        }
                        if country == "US":
                            r["dateTime _2"] = ret_date
                            rows["02_Returns_Shopify"].append(r)
                        else:
                            r.update({"Date_Key_Currency_Rate": ret_date, "Rate": rate,
                                      "Returns_USD": -round(gross - disc, 2), "dateTime 2": ret_date})
                            rows["02_Returns_Shopify_CA"].append(r)

                elif mkt == "Amazon":
                    settlement += 1
                    if country == "US":
                        rows["Amazon_US_Orders"].append({
                            "date/time": ds, "settlement id": settlement, "type": "Order", "order id": oid,
                            "sku": s["sku"], "quantity": qty, "order state": "Shipped", "product sales": gross,
                            "Marketplace": "Amazon", "price": cogs, "Freight": freight,
                            "promotional rebates": 0, "Ship to Amazon": round(qty * s["upb"] ** -1 * 18, 2),
                            "2022Jan1-2022Dec31CustomUnifiedTransaction.csv": "synthetic.csv",
                        })
                        if returned:
                            rows["Amazon_US_Returns"].append({
                                "date/time": ret_date, "settlement id": settlement, "type": "Refund", "order id": oid,
                                "sku": s["sku"], "quantity": qty, "order state": "Refunded",
                                "product sales": -gross, "Marketplace": "Amazon", "price": round(cogs * 0.5, 2),
                                "2022Jan1-2022Dec31CustomUnifiedTransaction.csv": "synthetic.csv",
                            })
                    else:
                        rows["Amazon_CA_Orders"].append({
                            "2023Jan1-2023Dec31CustomTransaction.csv": "synthetic.csv", "date/time": ds,
                            "settlement id": settlement, "type": "Order", "order id": oid, "quantity": qty,
                            "order state": "Shipped", "product sales": round(gross / rate, 2), "sku": s["sku"],
                            "Date_Key": ds, "Rate": rate, "Sales USD": gross, "price": cogs, "Freight": freight,
                        })
                        if returned:
                            rows["Amazon_CA_Returns"].append({
                                "2023Jan1-2023Dec31CustomTransaction.csv": "synthetic.csv", "date/time": ret_date,
                                "settlement id": settlement, "type": "Refund", "order id": oid, "sku": s["sku"],
                                "quantity": qty, "order state": "Refunded", "product sales": -round(gross / rate, 2),
                                "Date_Key": ret_date, "Rate": rate, "Returns USD": -gross, "price": round(cogs * 0.5, 2),
                            })
                else:
                    rows["01_Wayfair_Sales"].append({
                        "Source.Name": "synthetic.csv", "Warehouse Name": "CastleGate East", "Store Name": "Wayfair",
                        "PO Number": oid, "PO Date": ds, "Order Status": "Shipped", "SKU": s["sku"],
                        "Quantity": qty, "Wholesale Price": round(gross / qty, 2), "Sales": gross,
                        "price": cogs, "Freight": freight,
                    })
                    if returned:
                        rows["02_Wayfair Returns"].append({
                            "PO number": oid, "Settlement date": ret_date, "Status": "Processed", "sku": s["sku"],
                            "Product Cost Amount": gross, "Total Deduction Amount": -gross,
                            "price": round(cogs * 0.5, 2),
                        })
    d += timedelta(days=1)

# ----------------------------------------------------------------------------
# 4. Dimension and P&L tables
# ----------------------------------------------------------------------------
rows["Mappings_new"] = [{
    "sku": s["sku"], "ColorCode": s["color"][:3].upper(), "product_collection": f'{s["collection"]} {s["product"]}',
    "product": s["product"], "color": s["color"], "price": s["cogs"], "unitsInBox": s["upb"],
    "boxCode": f'BX-{s["upb"]:02d}', "volume": round(0.02 * 12 / s["upb"], 3),
    "ABC": "A" if s["weight"] > 0.004 else ("B" if s["weight"] > 0.0015 else "C"),
    "Main Color": s["color"], "Subgroup": s["product"], "collection_Cut": s["collection"],
    "Size Group": s["size"], "Price Group": "Premium" if s["price"] > 150 else ("Mid" if s["price"] > 80 else "Entry"),
    "Product&Color": f'{s["product"]} {s["color"]}', "Color&Code": f'{s["color"]} {s["color"][:3].upper()}',
    "Копия ColorCode.1": s["color"][:3].upper(), "SKU name": f'{s["collection"]} {s["product"]} {s["color"]} {s["size"]}',
    "cards4": "", "cards5": "", "Freight": s["freight"], "cards6": "",
    "Ship to Amazon": round(18 / s["upb"], 2), "SkuPart": s["sku"][3:], "Sale Price": f'{s["price"]:.2f}',
} for s in skus]

rows["Country"] = [{"Country": "US"}, {"Country": "CA"}]
rows["Marketplace"] = [{"Marketplace": m} for m in ("Shopify", "Amazon", "Wayfair")]

# monthly sales per channel -> P&L cost lines
monthly = {}
for t, key, val in [("01_Orders_Shopify", "dateTime", "grosSales"), ("01_Orders_Shopify_CA", "dateTime", "GrossSales_USD"),
                    ("Amazon_US_Orders", "date/time", "product sales"), ("Amazon_CA_Orders", "date/time", "Sales USD"),
                    ("01_Wayfair_Sales", "PO Date", "Sales")]:
    mkt = "Shopify" if "Shopify" in t else ("Amazon" if "Amazon" in t else "Wayfair")
    for r in rows[t]:
        k = (r[key][:7], mkt)
        monthly[k] = monthly.get(k, 0) + r[val]
COST_RATES = {  # share of channel sales
    "Shopify": {"Advertising": 0.21, "Comissions": 0.025, "Shipping": 0.085},
    "Amazon":  {"Advertising": 0.13, "Comissions": 0.155},
    "Wayfair": {"Advertising": 0.04, "Comissions": 0.05},
}
inc = []
for (ym, mkt), sales in sorted(monthly.items()):
    for grp, rate in COST_RATES[mkt].items():
        inc.append({"Account": f"{mkt} {grp}", "Date": f"{ym}-01", "Sum": round(sales * rate * random.uniform(0.9, 1.1), 2),
                    "Group": grp, "Marketplace": mkt, "Country": "US"})
for ym in sorted({k[0] for k in monthly}):
    inc.append({"Account": "Operating expenses", "Date": f"{ym}-01", "Sum": round(random.uniform(150000, 185000), 2),
                "Group": "Opex", "Marketplace": "Other", "Country": "US"})
rows["Income_Statement"] = inc

rows["CAD_USD_Historical_Data"] = [
    {"Date": (START + timedelta(days=i)).isoformat(), "Rate": CAD_RATE[(START + timedelta(days=i)).year],
     "Date_Key": (START + timedelta(days=i)).isoformat()}
    for i in range((END - START).days + 1)]

# ----------------------------------------------------------------------------
# 5. Write CSV files (column order = model's source columns)
# ----------------------------------------------------------------------------
for table, data in rows.items():
    cols = [c["src"] for c in SCHEMA[table]["cols"] if not c["calc"]]
    fname = table.replace(" ", "_") + ".csv"
    with open(os.path.join(OUT, fname), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for r in data:
            w.writerow({c: r.get(c, "") for c in cols})
    print(f"{fname:45s} {len(data):>8,d} rows")
