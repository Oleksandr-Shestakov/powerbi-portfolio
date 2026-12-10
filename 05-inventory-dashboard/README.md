# Inventory Health Dashboard — stock, availability and frozen stock

**Type:** real work project, rebuilt on synthetic data
**Tools:** Power BI · DAX · Power Query (M) · Python (data generation)

![Stock and availability](images/01_stock_and_availability.png)

> **About the data.** At work this analysis lived in two large Power BI reports with more than 25 pages: daily stock control and a separate frozen-stock model. For this portfolio, the key logic was rebuilt as one compact two-page report on **synthetic data** for a fictional brand, *Nordhaven Home* (the same fictional company as in the [Sales & Returns](../03-sales-returns-dashboard) and [Financial](../04-financial-dashboard) dashboards). Unit sales come from the synthetic orders of the Sales & Returns project. Stock, containers and locations are simulated by [`data/generate_data.py`](data/generate_data.py). Numbers and insights on this page describe the fictional company only.

---

## Business problem

The company sells about 650 SKUs (furniture covers in many collections, sizes and colors) through its own store, Amazon and Wayfair. Goods come by sea in containers with a 3-month lead time, so every buying mistake stays in the warehouse for months.

Two questions matter every week:

- **Will we run out?** Which fast sellers have less than a month of stock, and when does the next container arrive?
- **What is stuck?** How much money sits in stock that will not sell within a normal period, and in which collections and SKUs?

## Report pages

| Page | What it answers |
|---|---|
| **Stock and Availability** | Headline sentence written by DAX. Six KPI cards with a traffic-light status against the norm: stock value, units, days of cover, out-of-stock rate, frozen share and inbound containers. Stock vs units sold for 24 months, stock value by location, days of cover by velocity class, a stock-out risk list with the next container date, and containers arriving in 60 days. |
| **Frozen Stock** | Frozen value and share with status, excess units, stock in discontinued SKUs. Frozen share by month against the 12% target and 18% limit, stock value split into healthy, excess and discontinued by velocity class, frozen stock by collection, the most frozen SKUs and a short note on the method. |

Both pages filter by an **as-of month**, collection and velocity class. Choosing an earlier month shows the warehouse as it was at the end of that month, with the trend charts ending there.

![Frozen stock](images/02_frozen_stock.png)

## KPI statuses

| KPI | On target | Watch | Action needed |
|---|---|---|---|
| Stock value vs PY | grows no faster than sales (+5 pp) | up to +15 pp faster | more than +15 pp faster |
| Days of cover | 90–120 days | 60–150 days | outside 60–150 |
| Out-of-stock SKUs | ≤ 3% of active SKUs | ≤ 6% | more than 6% |
| Frozen share of stock value | ≤ 12% | ≤ 18% | more than 18% |

## How frozen stock is measured

The hybrid YoY method from the original model, calculated per SKU at each month end:

1. **Expected demand** = units sold in the same upcoming period last year, over the norm cover: 7.5 months (225 days) for velocity classes A–B and 6.5 months (195 days) for C–D.
2. **Frozen units** = stock above that demand, valued at unit cost.
3. **Discontinued SKUs**: all remaining stock is frozen. **New SKUs** with less than 12 months of sales are excluded.

Velocity classes come from the last 12 months of unit sales: A = top 50% of units, B = next 30%, C = next 15%, D = the rest.

## Data model

```
  Calendar (month) ──┬── Stock    (month-end units and value by SKU and location, 63k rows)
                     └── Sales    (units sold by SKU and month)
  Dim_SKU ───────────┼── Stock, Sales, Inbound (containers: ETA, SKU, units)
  Dim_Location ──────┘
  Snapshot (as-of month, disconnected)
```

## DAX highlights

73 measures in display folders; the logic is explained in [`dax/measures.md`](dax/measures.md).

- **As-of logic:** a disconnected `Snapshot` table plus `ISINSCOPE` lets one measure serve both KPI cards (as of the selected month) and 24-month trend charts that end at that month.
- **Frozen stock per SKU** with `SUMX` over SKUs: stock at the snapshot vs last year's demand for the next 6.5 or 7.5 months, including the half-month part of the norm.
- **Out-of-stock rate** counts only active SKUs: launched, not discontinued and sold in the last 3 months.
- **Traffic-light statuses** as small measures that drive the colors of KPI subtitles and accent bars.
- **Locale-independent display:** values in thousands with a fixed `$#,0"K"` format string.

## Insights from the synthetic data (as of November 2026)

- **Stock grows faster than sales:** stock at cost is $754K, 19% more than a year ago, while 12-month unit sales grew 9%.
- **Availability is good:** 99 days of cover, inside the 90–120 norm, and only 2.6% of active SKUs (15 of 586) are out of stock.
- **The problem is the tail:** D-class SKUs have 344 days of cover and C-class 180, against 50 and 100 days for A and B.
- **Frozen stock is above the limit:** $144K, or 19.1% of stock value (17.0% a year ago). Three fading collections, Embossed, Velour and Softline Print, hold about two thirds of it. They are the first candidates for a clearance plan and for smaller reorders.

## Repository contents

```
├── README.md
├── images/   page screenshots
├── report/   Power BI file (.pbix) with synthetic data
├── data/     synthetic CSV files + generate_data.py
└── dax/      DAX measures with explanations
```

**To open the report:** open `report/Nordhaven_Inventory.pbix` in Power BI Desktop. The data is already loaded.

**To refresh from the CSV files:** copy the files from `data/` to a folder, for example `C:\NordhavenData\`. If you use a different folder, set **DataFolder** to it under *Transform data → Edit parameters*, with a `\` at the end. Then click **Refresh**.

To generate a new dataset, run `python data/generate_data.py <sales_returns_data_folder> <output_folder>`.

---

*Report design, data model and DAX: Oleksandr Shestakov. Company name and all figures are fictional.*
