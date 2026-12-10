"""
Synthetic general ledger for the Nordhaven Home financial dashboard.

Revenue, returns and product cost per channel and month are taken from the
synthetic order-level data of the Sales & Returns project (same fictional
company), so both portfolio dashboards tell a consistent story. All other
P&L lines (marketplace fees, advertising, payroll, warehouse, software, ...)
are generated as realistic shares of sales or fixed monthly costs with noise.
No real company data is used.

Usage: python generate_data.py <sales_returns_csv_folder> <output_folder>
"""
import csv
import os
import random
import sys
from collections import defaultdict
from datetime import date, timedelta
import calendar

random.seed(42)
SRC = sys.argv[1] if len(sys.argv) > 1 else "../03-sales-returns-dashboard/data"
OUT = sys.argv[2] if len(sys.argv) > 2 else "data"
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Monthly revenue, returns and COGS by channel from the order-level data
# ---------------------------------------------------------------------------
m = defaultdict(lambda: defaultdict(float))   # (ym, channel) -> metric -> value


def read(fn):
    with open(os.path.join(SRC, fn), encoding="utf-8") as f:
        yield from csv.DictReader(f)


for r in read("01_Orders_Shopify.csv"):
    k = (r["dateTime"][:7], "Shopify US"); m[k]["sales"] += float(r["grosSales"]); m[k]["disc"] += float(r["discounts"]); m[k]["cogs"] += float(r["price"]); m[k]["freight"] += float(r["Freight"])
for r in read("02_Returns_Shopify.csv"):
    k = (r["dateTime"][:7], "Shopify US"); m[k]["ret"] += float(r["returns"]); m[k]["cogs_ret"] += float(r["price"])
for r in read("01_Orders_Shopify_CA.csv"):
    k = (r["dateTime"][:7], "Shopify CA"); m[k]["sales"] += float(r["GrossSales_USD"]); m[k]["disc"] += float(r["Discount_USD"]); m[k]["cogs"] += float(r["price"]); m[k]["freight"] += float(r["Freight"])
for r in read("02_Returns_Shopify_CA.csv"):
    k = (r["dateTime"][:7], "Shopify CA"); m[k]["ret"] += float(r["Returns_USD"]); m[k]["cogs_ret"] += float(r["price"])
for r in read("Amazon_US_Orders.csv"):
    k = (r["date/time"][:7], "Amazon US"); m[k]["sales"] += float(r["product sales"]); m[k]["cogs"] += float(r["price"]); m[k]["freight"] += float(r["Freight"]) + float(r["Ship to Amazon"])
for r in read("Amazon_US_Returns.csv"):
    k = (r["date/time"][:7], "Amazon US"); m[k]["ret"] += float(r["product sales"]); m[k]["cogs_ret"] += float(r["price"])
for r in read("Amazon_CA_Orders.csv"):
    k = (r["date/time"][:7], "Amazon CA"); m[k]["sales"] += float(r["Sales USD"]); m[k]["cogs"] += float(r["price"]); m[k]["freight"] += float(r["Freight"])
for r in read("Amazon_CA_Returns.csv"):
    k = (r["date/time"][:7], "Amazon CA"); m[k]["ret"] += float(r["Returns USD"]); m[k]["cogs_ret"] += float(r["price"])
for r in read("01_Wayfair_Sales.csv"):
    k = (r["PO Date"][:7], "Wayfair US"); m[k]["sales"] += float(r["Sales"]); m[k]["cogs"] += float(r["price"]); m[k]["freight"] += float(r["Freight"])
for r in read("02_Wayfair_Returns.csv"):
    k = (r["Settlement date"][:7], "Wayfair US"); m[k]["ret"] -= float(r["Product Cost Amount"]); m[k]["cogs_ret"] += float(r["price"])

months = sorted({k[0] for k in m if "2023-01" <= k[0] <= "2026-11"})
channels = ["Amazon US", "Shopify US", "Wayfair US", "Amazon CA", "Shopify CA"]

# ---------------------------------------------------------------------------
# 2. Chart of accounts: (group, P&L line, account, counterparty, department)
# ---------------------------------------------------------------------------
FEES = {  # channel -> [(account, counterparty, share of sales)]
    "Amazon US": [("Referral fees", "Amazon Seller Services", 0.150), ("FBA fulfilment fees", "Amazon Seller Services", 0.055), ("Storage fees", "Amazon Seller Services", 0.010)],
    "Amazon CA": [("Referral fees", "Amazon Seller Services CA", 0.150), ("FBA fulfilment fees", "Amazon Seller Services CA", 0.070), ("Storage fees", "Amazon Seller Services CA", 0.015)],
    "Shopify US": [("Payment processing fees", "Payment processor", 0.029), ("Platform subscription", "E-commerce platform", 0.004)],
    "Shopify CA": [("Payment processing fees", "Payment processor", 0.031), ("Platform subscription", "E-commerce platform", 0.008)],
    "Wayfair US": [("Marketplace commission", "Wayfair", 0.045)],
}
FEE_LINE = {c: f"{c.split()[0]} {c.split()[1]} Fees" for c in channels}

ADS = {  # channel -> [(account, counterparty, share of sales)]
    "Shopify US": [("Search ads", "Search ads network", 0.085), ("Social ads", "Social ads network", 0.095), ("Affiliate & influencers", "Creators network", 0.018)],
    "Shopify CA": [("Search ads", "Search ads network", 0.11), ("Social ads", "Social ads network", 0.13)],
    "Amazon US": [("Sponsored products", "Amazon Ads", 0.115)],
    "Amazon CA": [("Sponsored products", "Amazon Ads", 0.14)],
    "Wayfair US": [("Sponsored listings", "Wayfair", 0.035)],
}
FIXED = [  # (line, account, counterparty, department, base monthly $, yearly growth)
    ("Payroll & Contractors", "Salaries - operations", "Payroll", "Operations", 18000, 0.06),
    ("Payroll & Contractors", "Salaries - marketing", "Payroll", "Marketing", 12500, 0.08),
    ("Payroll & Contractors", "Salaries - finance & admin", "Payroll", "Finance", 7000, 0.04),
    ("Payroll & Contractors", "Customer service contractors", "Contractors", "Customer Service", 5500, 0.05),
    ("Payroll & Contractors", "Payroll taxes & benefits", "Payroll", "Operations", 4500, 0.06),
    ("Software & Services", "SaaS subscriptions", "Various SaaS", "Operations", 6000, 0.12),
    ("Software & Services", "Analytics & BI tools", "Various SaaS", "Finance", 2600, 0.15),
    ("Software & Services", "Legal & consulting", "Law firm", "Finance", 1800, 0.00),
    ("Admin Expenses", "Office & utilities", "Landlord", "Admin", 2100, 0.03),
    ("Admin Expenses", "Travel", "Various", "Admin", 900, 0.05),
    ("Accounting & Tax", "Accounting services", "Accounting firm", "Finance", 1900, 0.03),
    ("Bank Fees", "Bank & FX fees", "Bank", "Finance", 1400, 0.02),
]
VAR = [  # (line, account, counterparty, department, share of total sales)
    ("Warehouse", "3PL storage & handling", "3PL partner", "Operations", 0.024),
    ("Warehouse", "Warehouse rent", "Landlord", "Operations", 0.010),
    ("Shipping & Packaging", "Outbound shipping (own store)", "Parcel carrier", "Operations", None),   # % of Shopify sales
    ("Shipping & Packaging", "Packaging", "Packaging supplier", "Operations", 0.006),
    ("Inbound Freight & Duties", "Inbound freight & duties", "Freight forwarder", "Operations", 0.021),
]

GROUP = {
    "Sales": "Income", "Sales Returns": "Income",
    "COGS": "Cost of Goods Sold", "COGS Returns": "Cost of Goods Sold",
    **{FEE_LINE[c]: "Marketplace Fees" for c in channels},
    "Advertising": "Operating Expenses", "Payroll & Contractors": "Operating Expenses", "Warehouse": "Operating Expenses",
    "Shipping & Packaging": "Operating Expenses", "Inbound Freight & Duties": "Operating Expenses", "Software & Services": "Operating Expenses",
    "Admin Expenses": "Operating Expenses", "Bank Fees": "Operating Expenses", "Accounting & Tax": "Operating Expenses",
}

# ---------------------------------------------------------------------------
# 3. Monthly P&L amounts -> split into dated transactions
# ---------------------------------------------------------------------------
rows = []
month_totals = defaultdict(float)  # (ym, line, channel) -> amount (for budget)


def noise(s=0.06):
    return random.uniform(1 - s, 1 + s)


def post(ym, line, channel, account, counterparty, dept, amount, n=None):
    if abs(amount) < 0.5:
        return
    y, mo = map(int, ym.split("-"))
    days = calendar.monthrange(y, mo)[1]
    n = n or random.randint(2, 6)
    weights = [random.random() + 0.3 for _ in range(n)]
    tot = sum(weights)
    for w in weights:
        d = date(y, mo, random.randint(1, days))
        rows.append({"Date": d.isoformat(), "Group": GROUP[line], "Line": line, "Account": account,
                     "Counterparty": counterparty, "Channel": channel, "Department": dept,
                     "Amount": round(amount * w / tot, 2)})
    month_totals[(ym, line, channel)] += amount


for ym in months:
    yr = int(ym[:4]); t = (yr - 2023) + (int(ym[5:]) - 1) / 12
    total_sales = sum(m[(ym, c)]["sales"] for c in channels)
    for c in channels:
        v = m.get((ym, c))
        if not v or v["sales"] <= 0:
            continue
        sales, ret = v["sales"], v["ret"]
        post(ym, "Sales", c, f"Sales - {c}", c.split()[0], "Sales", sales, n=8)
        post(ym, "Sales Returns", c, f"Refunds - {c}", "Customers", "Sales", ret, n=6)
        post(ym, "COGS", c, "Cost of goods sold", "Inventory", "Operations", -(v["cogs"] + v["freight"] * 0.4), n=4)
        post(ym, "COGS Returns", c, "Returned goods to stock", "Inventory", "Operations", v["cogs_ret"], n=3)
        if v["disc"]:
            post(ym, "COGS", c, "Promotional discounts", "Customers", "Marketing", v["disc"] * 0.0, n=1)
        for acc, cp, share in FEES[c]:
            post(ym, FEE_LINE[c], c, acc, cp, "Sales", -sales * share * noise())
        for acc, cp, share in ADS[c]:
            # advertising efficiency gets slightly worse on Amazon over time
            drift = 1 + (0.04 * t if c.startswith("Amazon") else -0.01 * t)
            seas = 1.25 if ym[5:] in ("11", "12") else 1.0
            post(ym, "Advertising", c, acc, cp, "Marketing", -sales * share * 0.92 * drift * seas * noise(0.1))
    for line, acc, cp, dept, base, g in FIXED:
        post(ym, line, "Company-wide", acc, cp, dept, -base * (1 + g) ** t * noise(0.04))
    for line, acc, cp, dept, share in VAR:
        if share is None:
            sh = m[(ym, "Shopify US")]["sales"] + m[(ym, "Shopify CA")]["sales"]
            post(ym, line, "Shopify US", acc, cp, dept, -sh * 0.082 * noise())
        else:
            post(ym, line, "Company-wide", acc, cp, dept, -total_sales * share * noise())

# ---------------------------------------------------------------------------
# 4. Budget for 2025 and 2026: prior-year actual x target, by month/line/channel
# ---------------------------------------------------------------------------
TARGET = {"Income": 1.10, "Cost of Goods Sold": 1.08, "Marketplace Fees": 1.08, "Operating Expenses": 1.04}
budget = []
for (ym, line, ch), amt in sorted(month_totals.items()):
    yr = int(ym[:4])
    if yr not in (2024, 2025):
        continue
    by = yr + 1
    if by == 2026 and ym[5:] == "12":
        continue   # no actuals for Dec 2026 yet
    budget.append({"Date": f"{by}-{ym[5:]}-01", "Group": GROUP[line], "Line": line, "Channel": ch,
                   "Amount": round(amt * TARGET[GROUP[line]] * random.uniform(0.97, 1.03), 2)})

# ---------------------------------------------------------------------------
# 5. P&L layout (rows of the income statement)
# ---------------------------------------------------------------------------
L = [  # (id, description, level1, level2, sort, type)  type: H=header/total, D=detail, P=percent
    ("REV", "Net Revenue", "Net Revenue", "Net Revenue", 1, "H"),
    ("REV-S", "Sales", "Net Revenue", "Sales", 1, "D"),
    ("REV-R", "Sales Returns", "Net Revenue", "Sales Returns", 1, "D"),
    ("COGS", "Cost of Goods Sold", "Cost of Goods Sold", "Cost of Goods Sold", 2, "H"),
    ("COGS-C", "COGS", "Cost of Goods Sold", "COGS", 2, "D"),
    ("COGS-R", "COGS Returns", "Cost of Goods Sold", "COGS Returns", 2, "D"),
    ("GP", "Gross Profit", "Gross Profit", "Gross Profit", 3, "H"),
    ("GM", "Gross Margin, %", "Gross Margin, %", "Gross Margin, %", 4, "P"),
    ("FEES", "Marketplace Fees", "Marketplace Fees", "Marketplace Fees", 5, "H"),
] + [(f"FEES-{i}", FEE_LINE[c], "Marketplace Fees", FEE_LINE[c], 5, "D") for i, c in enumerate(channels)] + [
    ("CP", "Contribution after Fees", "Contribution after Fees", "Contribution after Fees", 6, "H"),
    ("CM", "Contribution Margin, %", "Contribution Margin, %", "Contribution Margin, %", 7, "P"),
    ("OPEX", "Operating Expenses", "Operating Expenses", "Operating Expenses", 8, "H"),
] + [(f"OPEX-{i}", ln, "Operating Expenses", ln, 8, "D") for i, ln in enumerate(
    ["Advertising", "Payroll & Contractors", "Warehouse", "Shipping & Packaging", "Inbound Freight & Duties", "Software & Services",
     "Admin Expenses", "Bank Fees", "Accounting & Tax"])] + [
    ("OP", "Operating Profit", "Operating Profit", "Operating Profit", 9, "H"),
    ("OM", "Operating Margin, %", "Operating Margin, %", "Operating Margin, %", 10, "P"),
]


def write(fn, data, cols):
    with open(os.path.join(OUT, fn), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(data)
    print(f"{fn:25s} {len(data):>7,d} rows")


rows.sort(key=lambda r: r["Date"])
write("GL_Transactions.csv", rows, ["Date", "Group", "Line", "Account", "Counterparty", "Channel", "Department", "Amount"])
write("Budget.csv", budget, ["Date", "Group", "Line", "Channel", "Amount"])
write("PL_Structure.csv", [{"LineNr": i + 1, "LineID": a, "Description": ("\u00a0" * 5 + b) if f == "D" else b, "Level1": c, "Level2": d, "Level1Sort": e, "Type": f}
                           for i, (a, b, c, d, e, f) in enumerate(L)],
      ["LineNr", "LineID", "Description", "Level1", "Level2", "Level1Sort", "Type"])
order = [l[3] for l in L if l[5] == "D"]
write("Dim_Line.csv", [{"Line": ln, "Group": GROUP[ln], "LineSort": order.index(ln) + 1,
                        "GroupSort": ["Income", "Cost of Goods Sold", "Marketplace Fees", "Operating Expenses"].index(GROUP[ln]) + 1}
                       for ln in order], ["Line", "Group", "LineSort", "GroupSort"])
write("Dim_Channel.csv", [{"Channel": c, "Marketplace": c.split()[0] if c != "Company-wide" else "Company-wide",
                           "Country": c.split()[1] if c != "Company-wide" else "All", "ChannelSort": i + 1}
                          for i, c in enumerate(channels + ["Company-wide"])],
      ["Channel", "Marketplace", "Country", "ChannelSort"])
