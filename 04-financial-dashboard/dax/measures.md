# DAX measures — Nordhaven Home financial dashboard

The model has **96 measures** in a `_Measures` table, organized in display folders. This page shows the logic of each folder.

## 0. Base

Raw sums and the **scenario switch**. Every P&L measure is built on `[Amt]`, so the same measure returns actuals or budget depending on the `Scenario` table.

### Actual

```dax
SUM ( GL[Amount] )
```

### Budget Amt

```dax
SUM ( Budget[Amount] )
```

### Amt

```dax
-- Scenario switch: the same P&L measures return actuals or budget
SWITCH (
    SELECTEDVALUE ( Scenario[Scenario], "Actual" ),
    "Budget", [Budget Amt],
    [Actual]
)
```

### Last Actual Date

```dax
CALCULATE ( MAX ( GL[Date] ), REMOVEFILTERS () )
```

## 1. P&L

P&L lines. Amounts are signed as in the ledger: income is positive, costs are negative, so every subtotal is a plain sum.

### Sales

```dax
CALCULATE ( [Amt], Dim_Line[Line] = "Sales" )
```

### Sales Returns

```dax
CALCULATE ( [Amt], Dim_Line[Line] = "Sales Returns" )
```

### Net Revenue

```dax
CALCULATE ( [Amt], Dim_Line[Group] = "Income" )
```

### COGS

```dax
CALCULATE ( [Amt], Dim_Line[Group] = "Cost of Goods Sold" )
```

### Gross Profit

```dax
[Net Revenue] + [COGS]
```

### Marketplace Fees

```dax
CALCULATE ( [Amt], Dim_Line[Group] = "Marketplace Fees" )
```

### Contribution

```dax
[Gross Profit] + [Marketplace Fees]
```

### OPEX

```dax
CALCULATE ( [Amt], Dim_Line[Group] = "Operating Expenses" )
```

### Operating Profit

```dax
[Contribution] + [OPEX]
```

### Advertising

```dax
CALCULATE ( [Amt], Dim_Line[Line] = "Advertising" )
```

### Payroll

```dax
CALCULATE ( [Amt], Dim_Line[Line] = "Payroll & Contractors" )
```

## 2. Ratios

Margins and efficiency ratios.

### Gross Margin %

```dax
DIVIDE ( [Gross Profit], [Net Revenue] )
```

### Contribution Margin %

```dax
DIVIDE ( [Contribution], [Net Revenue] )
```

### Operating Margin %

```dax
DIVIDE ( [Operating Profit], [Net Revenue] )
```

### Return Rate

```dax
DIVIDE ( - [Sales Returns], [Sales] )
```

### OPEX % of Revenue

```dax
DIVIDE ( - [OPEX], [Net Revenue] )
```

### Advertising % of Revenue

```dax
DIVIDE ( - [Advertising], [Net Revenue] )
```

### ROAS

```dax
DIVIDE ( [Net Revenue], - [Advertising] )
```

### Fees % of Revenue

```dax
DIVIDE ( - [Marketplace Fees], [Net Revenue] )
```

## 3. Prior year

Same measures for the same period last year (`SAMEPERIODLASTYEAR`) and the change vs PY. All 18 follow one pattern; two examples are shown.

Measures in this folder: `Net Revenue PY`, `Gross Profit PY`, `Contribution PY`, `OPEX PY`, `Operating Profit PY`, `Advertising PY`, `Sales PY`, `Gross Margin % PY`, `Contribution Margin % PY`, `Operating Margin % PY`, `Return Rate PY`, `OPEX % of Revenue PY`, `ROAS PY`, `Net Revenue vs PY %`, `Gross Profit vs PY %`, `Contribution vs PY %`, `Operating Profit vs PY %`, `OPEX vs PY %`

### Net Revenue PY

```dax
CALCULATE ( [Net Revenue], SAMEPERIODLASTYEAR ( Calendar[Date] ) )
```

### Net Revenue vs PY %

```dax
DIVIDE ( [Net Revenue] - [Net Revenue PY], ABS ( [Net Revenue PY] ) )
```

## 4. Budget

Same measures for the budget scenario and the variance vs budget. All 18 follow one pattern; two examples are shown.

Measures in this folder: `Net Revenue Budget`, `Gross Profit Budget`, `Contribution Budget`, `OPEX Budget`, `Operating Profit Budget`, `Advertising Budget`, `Sales Budget`, `Gross Margin % Budget`, `Contribution Margin % Budget`, `Operating Margin % Budget`, `Return Rate Budget`, `OPEX % of Revenue Budget`, `ROAS Budget`, `Net Revenue vs Budget %`, `Gross Profit vs Budget %`, `Contribution vs Budget %`, `Operating Profit vs Budget %`, `OPEX vs Budget %`

### Net Revenue Budget

```dax
CALCULATE ( [Net Revenue], Scenario[Scenario] = "Budget" )
```

### Net Revenue vs Budget %

```dax
DIVIDE ( [Net Revenue] - [Net Revenue Budget], ABS ( [Net Revenue Budget] ) )
```

## 5. Charts

Helper measures for visuals: positive values for cost charts and the bridge (waterfall) steps.

### OPEX (abs)

```dax
- [OPEX]
```

### OPEX PY (abs)

```dax
- [OPEX PY]
```

### OPEX Budget (abs)

```dax
- [OPEX Budget]
```

### Advertising (abs)

```dax
- [Advertising]
```

### Bridge Value

```dax
SWITCH (
    SELECTEDVALUE ( Bridge[Step] ),
    "Net revenue", [Net Revenue],
    "COGS", [COGS],
    "Marketplace fees", [Marketplace Fees],
    "Advertising", [Advertising],
    "Payroll", [Payroll],
    "Other OPEX", [OPEX] - [Advertising] - [Payroll]
)
```

## 6. Labels

Text measures for KPI subtitles and the headline, plus `Sgn` measures that drive the green/red conditional formatting. One example of each kind is shown.

Measures in this folder: `Lbl Net Revenue`, `Sgn Net Revenue`, `Lbl Gross Profit`, `Sgn Gross Profit`, `Lbl Contribution`, `Sgn Contribution`, `Lbl Operating Profit`, `Sgn Operating Profit`, `Lbl OPEX`, `Sgn OPEX`, `Lbl Margins`, `Headline`, `Period Label`, `Lbl OPEX Ratio`, `Sgn OPEX Ratio`, `Lbl Advertising`, `Sgn Advertising`, `Lbl ROAS`, `Sgn ROAS`, `Lbl Gross Margin`, `Lbl Contribution Margin`, `Lbl Operating Margin`

### Lbl OPEX

```dax
VAR py = [OPEX PY]
VAR bu = [OPEX Budget]
VAR dpy = DIVIDE ( [OPEX] - py, py )
VAR dbu = DIVIDE ( [OPEX] - bu, bu )
RETURN
    IF ( ISBLANK ( py ), "no prior-year data",
        IF ( dpy >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( dpy ), "0.0%" ) & " vs PY"
    )
    & IF ( ISBLANK ( bu ), "", "   ·   " & IF ( dbu >= 0, "▲ ", "▼ " ) & FORMAT ( ABS ( dbu ), "0.0%" ) & " vs budget" )
```

### Sgn OPEX

```dax
[OPEX] - [OPEX PY]
```

### Lbl Margins

```dax
"Gross " & FORMAT ( [Gross Margin %], "0.0%" )
    & "   ·   Contribution " & FORMAT ( [Contribution Margin %], "0.0%" )
    & "   ·   Operating " & FORMAT ( [Operating Margin %], "0.0%" )
```

### Headline

```dax
VAR rev = [Net Revenue]
VAR dpy = [Net Revenue vs PY %]
VAR dbu = [Net Revenue vs Budget %]
VAR om = [Operating Margin %]
VAR ompy = [Operating Margin % PY]
RETURN
    "Net revenue " & FORMAT ( rev / 1000000, "$0.00" ) & "M ("
        & IF ( dpy >= 0, "+", "−" ) & FORMAT ( ABS ( dpy ), "0.0%" ) & " vs PY, "
        & IF ( dbu >= 0, "+", "−" ) & FORMAT ( ABS ( dbu ), "0.0%" ) & " vs budget)  ·  Operating margin "
        & FORMAT ( om, "0.0%" ) & " (" & IF ( om - ompy >= 0, "+", "−" ) & FORMAT ( ABS ( om - ompy ) * 100, "0.0" ) & " pp)"
```

## 7. P&L statement

The income statement matrix. One measure returns the right value for every row of the `PL_Structure` table, and a **dynamic format string** switches between `$` and `%` by row type.

### P&L Value

```dax
-- One measure drives the whole income statement: the row of PL_Structure
-- decides which P&L measure is returned (technique from the original model)
VAR _id = SELECTEDVALUE ( PL_Structure[LineID] )
VAR _tp = SELECTEDVALUE ( PL_Structure[Type] )
VAR _line = SELECTEDVALUE ( PL_Structure[Level2] )
RETURN
    IF ( HASONEVALUE ( PL_Structure[LineID] ),
        IF ( _tp = "D",
            CALCULATE ( [Amt], TREATAS ( { _line }, Dim_Line[Line] ) ),
            SWITCH ( _id,
                "REV", [Net Revenue],
                "COGS", [COGS],
                "GP", [Gross Profit],
                "GM", [Gross Margin %],
                "FEES", [Marketplace Fees],
                "CP", [Contribution],
                "CM", [Contribution Margin %],
                "OPEX", [OPEX],
                "OP", [Operating Profit],
                "OM", [Operating Margin %]
            )
        )
    )
```

Dynamic format string:

```dax
IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", "0.0%", "\$#,0;(\$#,0);\$#,0" )
```

### P&L PY

```dax
CALCULATE ( [P&L Value], SAMEPERIODLASTYEAR ( Calendar[Date] ) )
```

Dynamic format string:

```dax
IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", "0.0%", "\$#,0;(\$#,0);\$#,0" )
```

### P&L Budget

```dax
CALCULATE ( [P&L Value], Scenario[Scenario] = "Budget" )
```

Dynamic format string:

```dax
IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", "0.0%", "\$#,0;(\$#,0);\$#,0" )
```

### Δ vs PY

```dax
-- For amounts: % change, signed so that positive = better (more income or less cost).
-- For margin rows: difference in percentage points.
VAR a = [P&L Value]
VAR b = [P&L PY]
RETURN
    IF ( NOT ISBLANK ( a ) && NOT ISBLANK ( b ),
        IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", ( a - b ) * 100, DIVIDE ( a - b, ABS ( b ) ) )
    )
```

Dynamic format string:

```dax
IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", "+0.0"" pp"";-0.0"" pp""", "+0.0%;-0.0%;0.0%" )
```

### Δ vs Budget

```dax
-- For amounts: % change, signed so that positive = better (more income or less cost).
-- For margin rows: difference in percentage points.
VAR a = [P&L Value]
VAR b = [P&L Budget]
RETURN
    IF ( NOT ISBLANK ( a ) && NOT ISBLANK ( b ),
        IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", ( a - b ) * 100, DIVIDE ( a - b, ABS ( b ) ) )
    )
```

Dynamic format string:

```dax
IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "P", "+0.0"" pp"";-0.0"" pp""", "+0.0%;-0.0%;0.0%" )
```

### Δ vs Budget $

```dax
VAR a = [P&L Value]
VAR b = [P&L Budget]
RETURN IF ( SELECTEDVALUE ( PL_Structure[Type] ) = "D" && NOT ISBLANK ( b ), a - b )
```

### Row Style

```dax
-- 1 = total row, 2 = margin row, 0 = detail (used for conditional formatting)
SWITCH ( SELECTEDVALUE ( PL_Structure[Type] ), "H", 1, "P", 2, 0 )
```

## 8. Channels

Channel P&L with allocation of company-wide costs.

### Operating Profit (allocated)

```dax
-- Channel P&L: direct costs stay with the channel, company-wide costs
-- are allocated by the channel's share of net revenue
VAR ch = SELECTEDVALUE ( Dim_Channel[Channel] )
VAR direct = [Operating Profit]
VAR revShare = DIVIDE ( [Net Revenue], CALCULATE ( [Net Revenue], REMOVEFILTERS ( Dim_Channel ) ) )
VAR shared = CALCULATE ( [OPEX], REMOVEFILTERS ( Dim_Channel ), Dim_Channel[Channel] = "Company-wide" )
RETURN
    IF ( ISINSCOPE ( Dim_Channel[Channel] ),
        IF ( ch = "Company-wide", BLANK (), direct + revShare * shared ),
        [Operating Profit]
    )
```

### Operating Margin % (allocated)

```dax
DIVIDE ( [Operating Profit (allocated)], [Net Revenue] )
```

### Net Revenue (channels)

```dax
IF ( SELECTEDVALUE ( Dim_Channel[Channel] ) <> "Company-wide", [Net Revenue] )
```
