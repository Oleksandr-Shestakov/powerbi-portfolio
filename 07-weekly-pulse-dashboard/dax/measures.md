# DAX measures — Nordhaven Home · Weekly Pulse

138 measures in the `_Measures` table, grouped by display folder.

## 0. Base

### Sales
```dax
SUM ( Weekly_Channel[Sales] )
```

### Plan
```dax
SUM ( Weekly_Channel[Plan] )
```

### Units
```dax
SUM ( Weekly_Channel[Units] )
```

### Orders
```dax
SUM ( Weekly_Channel[Orders] )
```

### Sessions
```dax
SUM ( Weekly_Channel[Sessions] )
```

### Ad Spend
```dax
SUM ( Weekly_Channel[AdSpend] )
```

### Attributed Sales
```dax
SUM ( Weekly_Channel[AttributedSales] )
```

### Contribution
```dax
-- gross contribution before advertising: sales x channel contribution rate (after COGS, fees, shipping)
SUMX ( VALUES ( Dim_Channel[Channel] ), [Sales] * CALCULATE ( MAX ( Dim_Channel[ContributionRate] ) ) )
```

### Contribution after Ads
```dax
[Contribution] - [Ad Spend]
```

### AOV
```dax
DIVIDE ( [Sales], [Orders] )
```

### ROAS
```dax
DIVIDE ( [Sales], [Ad Spend] )
```

### TACOS
```dax
DIVIDE ( [Ad Spend], [Sales] )
```

### ACOS
```dax
DIVIDE ( [Ad Spend], [Attributed Sales] )
```

### Conversion Rate
```dax
DIVIDE ( [Orders], [Sessions] )
```

### Margin after Ads %
```dax
DIVIDE ( [Contribution after Ads], [Sales] )
```

## 1. Week

### Sel Week
```dax
-- week chosen in the Snapshot slicer; latest complete week when nothing is selected
COALESCE ( SELECTEDVALUE ( Snapshot[SnapIndex] ), CALCULATE ( MAX ( Snapshot[SnapIndex] ), REMOVEFILTERS ( Snapshot ) ) )
```

### Sel LY Week
```dax
LOOKUPVALUE ( Dim_Week[LYWeekIndex], Dim_Week[WeekIndex], [Sel Week] )
```

### Sel Week Title
```dax
LOOKUPVALUE ( Dim_Week[WeekTitle], Dim_Week[WeekIndex], [Sel Week] )
```

### Sales WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Sales LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Sales PW
```dax
VAR sel = [Sel Week] - 1 RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Plan WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Plan], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Units WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Units], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Units LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Units], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Orders WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Orders], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Orders LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Orders], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Orders PW
```dax
VAR sel = [Sel Week] - 1 RETURN CALCULATE ( [Orders], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Sessions WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Sessions], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Ad Spend WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Ad Spend], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Ad Spend LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Ad Spend], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Ad Spend PW
```dax
VAR sel = [Sel Week] - 1 RETURN CALCULATE ( [Ad Spend], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Contribution after Ads WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Contribution after Ads], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Contribution after Ads LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Contribution after Ads], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### AOV WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [AOV], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### AOV LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [AOV], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### ROAS WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [ROAS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### ROAS LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [ROAS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### TACOS WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [TACOS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### ACOS WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [ACOS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Conversion Rate WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Conversion Rate], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Conversion Rate LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Conversion Rate], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Margin after Ads % WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Margin after Ads %], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Margin after Ads % LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Margin after Ads %], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Sales WK K
```dax
[Sales WK] / 1000
```

### Sales YoY %
```dax
DIVIDE ( [Sales WK] - [Sales LY], [Sales LY] )
```

### Sales WoW %
```dax
DIVIDE ( [Sales WK] - [Sales PW], [Sales PW] )
```

### Sales vs Plan %
```dax
DIVIDE ( [Sales WK] - [Plan WK], [Plan WK] )
```

### Plan Attainment %
```dax
DIVIDE ( [Sales WK], [Plan WK] )
```

### Orders YoY %
```dax
DIVIDE ( [Orders WK] - [Orders LY], [Orders LY] )
```

### AOV YoY %
```dax
DIVIDE ( [AOV WK] - [AOV LY], [AOV LY] )
```

### ROAS YoY
```dax
[ROAS WK] - [ROAS LY]
```

### Spend YoY %
```dax
DIVIDE ( [Ad Spend WK] - [Ad Spend LY], [Ad Spend LY] )
```

### CR YoY pp
```dax
( [Conversion Rate WK] - [Conversion Rate LY] ) * 100
```

### Margin YoY pp
```dax
( [Margin after Ads % WK] - [Margin after Ads % LY] ) * 100
```

### Share of Sales WK
```dax
DIVIDE ( [Sales WK], CALCULATE ( [Sales WK], REMOVEFILTERS ( Dim_Channel ) ) )
```

## 2. Status

### Status Sales
```dax
VAR v = [Sales vs Plan %] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0, 1, v >= -0.05, 2, 3 )
```

### Status YoY
```dax
VAR v = [Sales YoY %] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0.03, 1, v >= 0, 2, 3 )
```

### Status ROAS
```dax
VAR v = [ROAS WK]
VAR t = DIVIDE ( [Sales WK], SUMX ( VALUES ( Dim_Channel[Channel] ), DIVIDE ( [Sales WK], CALCULATE ( MAX ( Dim_Channel[ROASTarget] ) ) ) ) )
RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= t, 1, v >= t * 0.9, 2, 3 )
```

### ROAS Target WK
```dax
-- sales-weighted ROAS target of the channels in context
DIVIDE ( [Sales WK], SUMX ( VALUES ( Dim_Channel[Channel] ), DIVIDE ( [Sales WK], CALCULATE ( MAX ( Dim_Channel[ROASTarget] ) ) ) ) )
```

### Status Margin
```dax
VAR v = [Margin YoY pp] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0, 1, v >= -1.5, 2, 3 )
```

### Status Orders
```dax
VAR v = [Orders YoY %] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0.03, 1, v >= 0, 2, 3 )
```

### Status YTD
```dax
VAR v = [YTD vs Plan %] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0, 1, v >= -0.03, 2, 3 )
```

## 3. Labels

### Lbl Sales
```dax
IF ( [Sales YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [Sales YoY %], "+0.0%;-0.0%" ) & " vs LY   ·   " & FORMAT ( [Sales vs Plan %], "+0.0%;-0.0%" ) & " vs plan   ·   " & FORMAT ( [Sales WoW %], "+0.0%;-0.0%" ) & " WoW"
```

### Lbl Channel
```dax
IF ( [Sales YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [Sales YoY %], "+0.0%;-0.0%" ) & " vs LY  ·  " & FORMAT ( [Plan Attainment %], "0%" ) & " of plan  ·  " & FORMAT ( [Share of Sales WK], "0%" ) & " of sales"
```

### Lbl Orders
```dax
IF ( [Orders YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [Orders YoY %], "+0.0%;-0.0%" ) & " vs LY  ·  " & FORMAT ( [Units WK], "#,0" ) & " units"
```

### Lbl AOV
```dax
IF ( [AOV YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [AOV YoY %], "+0.0%;-0.0%" ) & " vs LY ($" & FORMAT ( [AOV LY], "#,0" ) & ")"
```

### Lbl Spend
```dax
IF ( [Spend YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [Spend YoY %], "+0.0%;-0.0%" ) & " vs LY  ·  TACOS " & FORMAT ( [TACOS WK], "0.0%" )
```

### Lbl ROAS
```dax
FORMAT ( [ROAS YoY], "+0.00;-0.00" ) & "x vs LY  ·  target " & FORMAT ( [ROAS Target WK], "0.0" ) & "x"
```

### Lbl Margin
```dax
FORMAT ( [Margin after Ads % WK], "0.0%" ) & " of sales  ·  " & FORMAT ( [Margin YoY pp], "+0.0;-0.0" ) & " pp vs LY"
```

### Lbl YTD
```dax
IF ( [YTD YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [YTD YoY %], "+0.0%;-0.0%" ) & " vs LY  ·  " & FORMAT ( [YTD vs Plan %], "+0.0%;-0.0%" ) & " vs plan"
```

### Lbl Forecast
```dax
"LY pattern: " & FORMAT ( [Next Week LY Growth %], "+0.0%;-0.0%" ) & " week over week  ·  " & [Next Week Title]
```

### Lbl CR
```dax
FORMAT ( [CR YoY pp], "+0.00;-0.00" ) & " pp vs LY  ·  " & FORMAT ( [Sessions WK], "#,0" ) & " sessions"
```

### Headline
```dax
-- one-line management summary of the selected week
VAR chg = [Sales YoY %]
VAR tp = TOPN ( 1, VALUES ( Dim_Channel[Channel] ), [Sales YoY %], DESC )
VAR lw = TOPN ( 1, VALUES ( Dim_Channel[Channel] ), [Sales YoY %], ASC )
RETURN
    [Sel Week Title] & ":  net sales $" & FORMAT ( [Sales WK] / 1000, "#,0" ) & "K, " & FORMAT ( chg, "+0%;-0%" ) & " vs LY and "
        & FORMAT ( [Sales vs Plan %], "+0%;-0%" ) & " vs plan.  Strongest: " & MAXX ( tp, Dim_Channel[Channel] ) & " ("
        & FORMAT ( CALCULATE ( [Sales YoY %], tp ), "+0%;-0%" ) & "),  weakest: " & MAXX ( lw, Dim_Channel[Channel] ) & " ("
        & FORMAT ( CALCULATE ( [Sales YoY %], lw ), "+0%;-0%" ) & ")."
```

### Channel Title
```dax
"  " & SELECTEDVALUE ( Dim_Channel[Channel] ) & " US"
```

## 4. Trend

### In Window
```dax
VAR i = MAX ( Dim_Week[WeekIndex] ) VAR sel = [Sel Week]
RETURN IF ( HASONEVALUE ( Dim_Week[WeekIndex] ) && i > sel - 13 && i <= sel, 1 )
```

### Sales 13W
```dax
IF ( [In Window] = 1, [Sales] )
```

### Sales 13W K
```dax
IF ( [In Window] = 1, [Sales] / 1000 )
```

### Plan 13W
```dax
IF ( [In Window] = 1, [Plan] )
```

### Sales LY 13W
```dax
VAR ly = MAX ( Dim_Week[LYWeekIndex] )
RETURN IF ( [In Window] = 1, CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = ly ) )
```

### ROAS 13W
```dax
IF ( [In Window] = 1, [ROAS] )
```

### Conversion Rate 13W
```dax
IF ( [In Window] = 1, [Conversion Rate] )
```

### ACOS 13W
```dax
IF ( [In Window] = 1, [ACOS] )
```

### TACOS 13W
```dax
IF ( [In Window] = 1, [TACOS] )
```

### Margin 13W
```dax
IF ( [In Window] = 1, [Margin after Ads %] )
```

### Ad Spend 13W
```dax
IF ( [In Window] = 1, [Ad Spend] )
```

### YoY % 13W
```dax
VAR ly = MAX ( Dim_Week[LYWeekIndex] )
RETURN IF ( [In Window] = 1, DIVIDE ( [Sales] - CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = ly ),
    CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = ly ) ) )
```

## 5. Outlook

### Sel ISO Year
```dax
LOOKUPVALUE ( Dim_Week[ISOYear], Dim_Week[WeekIndex], [Sel Week] )
```

### Sel ISO Week
```dax
LOOKUPVALUE ( Dim_Week[ISOWeek], Dim_Week[WeekIndex], [Sel Week] )
```

### Sales YTD
```dax
VAR y = [Sel ISO Year] VAR w = [Sel ISO Week]
RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[ISOYear] = y, Dim_Week[ISOWeek] <= w )
```

### Sales YTD LY
```dax
VAR y = [Sel ISO Year] - 1 VAR w = [Sel ISO Week]
RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[ISOYear] = y, Dim_Week[ISOWeek] <= w )
```

### Plan YTD
```dax
VAR y = [Sel ISO Year] VAR w = [Sel ISO Week]
RETURN CALCULATE ( [Plan], REMOVEFILTERS ( Dim_Week ), Dim_Week[ISOYear] = y, Dim_Week[ISOWeek] <= w )
```

### Sales YTD K
```dax
[Sales YTD] / 1000
```

### YTD YoY %
```dax
DIVIDE ( [Sales YTD] - [Sales YTD LY], [Sales YTD LY] )
```

### YTD vs Plan %
```dax
DIVIDE ( [Sales YTD] - [Plan YTD], [Plan YTD] )
```

### Next Week Title
```dax
VAR e = LOOKUPVALUE ( Dim_Week[WeekEnd], Dim_Week[WeekIndex], [Sel Week] )
VAR w = LOOKUPVALUE ( Dim_Week[ISOWeek], Dim_Week[WeekIndex], [Sel LY Week] + 1 )
RETURN "next: W" & FORMAT ( w, "00" ) & " · " & FORMAT ( e + 1, "mmm d" ) & " – " & FORMAT ( e + 7, "mmm d" )
```

### Next Week LY Growth %
```dax
-- how the same pair of weeks moved last year
VAR ly = [Sel LY Week]
VAR a = CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = ly )
VAR b = CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = ly + 1 )
RETURN DIVIDE ( b - a, a )
```

### Next Week Forecast
```dax
-- naive seasonal forecast: this week's sales x last year's move into the next week
[Sales WK] * ( 1 + [Next Week LY Growth %] )
```

### Next Week Forecast K
```dax
[Next Week Forecast] / 1000
```

### Next Week Plan
```dax
-- plan of the next week: from the plan table when it exists, otherwise last year's next week x growth target
VAR sel = [Sel Week] + 1
VAR ly = [Sel LY Week] + 1
VAR p = CALCULATE ( [Plan], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
RETURN IF ( NOT ISBLANK ( p ), p,
    SUMX ( VALUES ( Dim_Channel[Channel] ),
        CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = ly ) * CALCULATE ( MAX ( Dim_Channel[PlanGrowth] ) ) ) )
```

### Forecast vs Plan %
```dax
DIVIDE ( [Next Week Forecast] - [Next Week Plan], [Next Week Plan] )
```

### Lbl Forecast Plan
```dax
"Plan $" & FORMAT ( [Next Week Plan] / 1000, "#,0" ) & "K  ·  forecast " & FORMAT ( [Forecast vs Plan %], "+0%;-0%" ) & " vs plan"
```

### Status Forecast
```dax
VAR v = [Forecast vs Plan %] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0, 1, v >= -0.05, 2, 3 )
```

### Sales Month CY
```dax
-- calendar view on page 3: months of the selected ISO year up to the selected week
VAR y = [Sel ISO Year] VAR sel = [Sel Week] VAR mo = SELECTEDVALUE ( Months[MonthNo] )
RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[ISOYear] = y, Dim_Week[MonthNo] = mo, Dim_Week[WeekIndex] <= sel ) / 1000
```

### Sales Month LY
```dax
VAR y = [Sel ISO Year] - 1 VAR mo = SELECTEDVALUE ( Months[MonthNo] )
RETURN CALCULATE ( [Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[ISOYear] = y, Dim_Week[MonthNo] = mo ) / 1000
```

## 6. Marketing

### PPC Spend
```dax
SUM ( Weekly_PPC[Spend] )
```

### Platform Sales
```dax
SUM ( Weekly_PPC[PlatformSales] )
```

### Pixel Sales
```dax
SUM ( Weekly_PPC[PixelSales] )
```

### Pixel Orders
```dax
SUM ( Weekly_PPC[PixelOrders] )
```

### Platform ROAS
```dax
DIVIDE ( [Platform Sales], [PPC Spend] )
```

### Pixel ROAS
```dax
DIVIDE ( [Pixel Sales], [PPC Spend] )
```

### CPA
```dax
DIVIDE ( [PPC Spend], [Pixel Orders] )
```

### New Customer %
```dax
AVERAGE ( Weekly_PPC[NewCustomerShare] )
```

### Earned Sales
```dax
SUM ( Weekly_Earned[Sales] )
```

### PPC Spend WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [PPC Spend], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Platform ROAS WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Platform ROAS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Pixel ROAS WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Pixel ROAS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Pixel Sales WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Pixel Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Pixel Orders WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Pixel Orders], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### CPA WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [CPA], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### New Customer % WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [New Customer %], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Earned Sales WK
```dax
VAR sel = [Sel Week] RETURN CALCULATE ( [Earned Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Pixel ROAS LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Pixel ROAS], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Pixel ROAS YoY
```dax
[Pixel ROAS WK] - [Pixel ROAS LY]
```

### Earned Sales LY
```dax
VAR sel = [Sel LY Week] RETURN CALCULATE ( [Earned Sales], REMOVEFILTERS ( Dim_Week ), Dim_Week[WeekIndex] = sel )
```

### Earned YoY %
```dax
DIVIDE ( [Earned Sales WK] - [Earned Sales LY], [Earned Sales LY] )
```

### Earned Share WK
```dax
DIVIDE ( [Earned Sales WK], CALCULATE ( [Sales WK], Dim_Channel[Channel] = "Shopify" ) )
```

### Pixel ROAS 13W
```dax
IF ( [In Window] = 1, [Pixel ROAS] )
```

### Earned 13W K
```dax
IF ( [In Window] = 1, [Earned Sales] / 1000 )
```

### Lbl Earned
```dax
IF ( [Earned YoY %] >= 0, "▲ ", "▼ " ) & FORMAT ( [Earned YoY %], "+0.0%;-0.0%" ) & " vs LY  ·  " & FORMAT ( [Earned Share WK], "0%" ) & " of Shopify sales"
```

### Lbl Pixel
```dax
FORMAT ( [Pixel ROAS YoY], "+0.00;-0.00" ) & "x vs LY  ·  CPA $" & FORMAT ( [CPA WK], "#,0" )
```

### Status Pixel
```dax
VAR v = [Pixel ROAS YoY] RETURN SWITCH ( TRUE (), ISBLANK ( v ), BLANK (), v >= 0, 1, v >= -0.3, 2, 3 )
```

## 4. Trend

### Sales LY 13W K
```dax
[Sales LY 13W] / 1000
```

### Plan 13W K
```dax
[Plan 13W] / 1000
```

## 1. Week

### Ad Spend WK K
```dax
[Ad Spend WK] / 1000
```

### Contribution after Ads WK K
```dax
[Contribution after Ads WK] / 1000
```

## 6. Marketing

### PPC Spend WK K
```dax
[PPC Spend WK] / 1000
```

### Earned Sales WK K
```dax
[Earned Sales WK] / 1000
```

## 5. Outlook

### Next Week Forecast Text
```dax
"$" & FORMAT ( [Next Week Forecast] / 1000, "#,0" ) & "K"
```
