# Weekly Pulse — executive dashboard

A one-screen weekly report for the CEO and department heads of **Nordhaven Home**, a fictional direct-to-consumer home-textiles brand that sells on its own Shopify store, Amazon US and Wayfair.

The question it answers every Monday: **how did last week go, compared with last year and with the plan, and what should we expect next week?**

> All data is synthetic. Weekly sales come from the generated order data of project 03 (same fictional company); plan, ad spend, sessions, paid-media attribution and earned revenue are simulated around it.

## Pages

### 1. Pulse
![Pulse](images/01_weekly_pulse.png)

- **Headline**: a one-sentence summary written by DAX (sales vs last year and plan, strongest and weakest channel).
- **Net sales tile**: the selected week, % of plan, ad spend as % of sales, and a 13-week trend for this year, last year and plan.
- **Channel tiles** for Amazon, Shopify and Wayfair: sales, change vs last year, % of plan, share of sales, ROAS and a sparkline.
- **KPI row**: orders, AOV, ad spend, blended ROAS (against a sales-weighted target) and contribution after ads.
- **Channel scorecard** with a weekly change-vs-last-year bar chart.
- **Outlook**: a seasonal forecast for next week compared with its plan, and year-to-date sales vs last year and plan.

### 2. Channels
![Channels](images/02_channels.png)

One column per channel. Each column shows sales and contribution, orders, AOV and ROAS, sales vs last year and plan over 13 weeks, and one efficiency metric that matters for that channel: ACOS/TACOS for Amazon, conversion rate for Shopify, TACOS for Wayfair.

### 3. Marketing & Outlook
![Marketing & Outlook](images/03_marketing_outlook.png)

- Shopify paid media by source (Google, Meta, Microsoft): spend, **platform ROAS compared with pixel ROAS**, orders, CPA and new-customer share.
- Pixel ROAS trend by source.
- Earned revenue (email flows, campaigns, SEO, influencers).
- Net sales by month, this year vs last year.

## How it works

| Topic | Approach |
|---|---|
| Week selection | A disconnected `Snapshot` table drives a single-select slicer. Every measure reads the selected week with `SELECTEDVALUE` and falls back to the latest week. |
| Last year | Comparison uses the **same ISO week** of the previous year (`Dim_Week[LYWeekIndex]`), so weeks line up correctly around Black Friday. |
| Trends | `[In Window]` limits every chart to the 13 weeks ending at the selected week. Charts move with the slicer. |
| Plan | Last year's same ISO week (3-week smoothed) × a channel growth target. |
| Forecast | This week's sales × last year's change between the same two weeks. The forecast is compared with next week's plan. |
| Contribution after ads | Sales × channel contribution rate (after COGS, fees and shipping) − ad spend. |
| Status colours | Status measures (1 good / 2 watch / 3 bad) drive the accent bars and label colours through conditional formatting. |
| Text | Headline and KPI labels are DAX strings with ▲/▼ arrows, so the report reads like a written summary. |

**Design:** a bento grid layout. Cards come in different sizes, each channel has its own tint (Amazon orange, Shopify green, Wayfair purple), the accent is indigo and the Outlook card is dark.

## Model

- `Weekly_Channel`: week × channel. Sales, plan, units, orders, sessions, ad spend, attributed sales.
- `Weekly_PPC`: week × paid source. Spend, platform-reported sales, pixel sales, orders, new-customer share.
- `Weekly_Earned`: week × earned channel. Sales.
- `Dim_Week` (ISO weeks, last-year index), `Dim_Channel` (contribution rate, ROAS target, growth target).
- `Snapshot` and `Months`: disconnected tables for the slicer and the monthly view.
- 138 measures; see [dax/measures.md](dax/measures.md).

## Files

```
07-weekly-pulse-dashboard/
├── report/Nordhaven_Pulse.pbix
├── data/            CSV files + generate_data.py
├── dax/measures.md
└── images/
```

To refresh the data, put the CSV files in a folder and set the `DataFolder` parameter in Power Query (Transform data → Manage parameters) to that folder.
