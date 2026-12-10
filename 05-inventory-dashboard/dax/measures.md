# DAX measures — Nordhaven Home inventory dashboard

The model has **73 measures** in a `_Measures` table, organized in display folders. This page shows the key logic of each folder.

## 0. Snapshot

The report is built around an **as-of month**. A disconnected `Snapshot` table drives the slicer; on a monthly axis every point uses its own month, so the same measure works in cards (as of the selected month) and in trend charts (24 months up to that month).

### Selected Snapshot

```dax
-- Month chosen in the "As of" slicer; the latest month when nothing is selected
SELECTEDVALUE ( Snapshot[SnapshotIndex], MAX ( Snapshot[SnapshotIndex] ) )
```

### Snapshot Index

```dax
-- On a monthly axis each point uses its own month, everywhere else the "As of" month
IF ( ISINSCOPE ( Calendar[MonthLabel] ), MAX ( Calendar[MonthIndex] ), [Selected Snapshot] )
```

### Show Month

```dax
-- Trend charts show the 24 months up to the selected snapshot
VAR m = [Snapshot Index]
VAR s = [Selected Snapshot]
RETURN NOT ISINSCOPE ( Calendar[MonthLabel] ) || ( m <= s && m > s - 24 )
```

### Snapshot End Date

```dax
EOMONTH ( DATE ( 2023, 1, 1 ), [Snapshot Index] )
```

### Snapshot Label

```dax
FORMAT ( [Snapshot End Date], "mmm yyyy" )
```

## 1. Stock

Month-end stock in units and at cost, and the change against the same month last year.

Measures in this folder: `Stock Units`, `Stock Value`, `Stock Value PY`, `Stock Units PY`, `Stock Value vs PY %`, `Stock Units vs PY %`

### Stock Value

```dax
VAR m = [Snapshot Index]
RETURN IF ( [Show Month], CALCULATE ( SUM ( Stock[Value] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] = m ) )
```

### Stock Value PY

```dax
VAR m = [Snapshot Index] - 12
RETURN CALCULATE ( SUM ( Stock[Value] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] = m )
```

### Stock Value vs PY %

```dax
DIVIDE ( [Stock Value] - [Stock Value PY], [Stock Value PY] )
```

## 2. Sales and cover

Sales for the month, the last 3 and 12 months, and days of cover = stock / average daily sales of the last 3 months.

### Sales Units

```dax
VAR m = [Snapshot Index]
RETURN IF ( [Show Month], CALCULATE ( SUM ( Sales[Units] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] = m ) )
```

### Sales Units 3M

```dax
VAR m = [Snapshot Index]
RETURN CALCULATE ( SUM ( Sales[Units] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] > m - 3, Calendar[MonthIndex] <= m )
```

### Sales Units 12M

```dax
VAR m = [Snapshot Index]
RETURN CALCULATE ( SUM ( Sales[Units] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] > m - 12, Calendar[MonthIndex] <= m )
```

### Sales Units 12M PY

```dax
VAR m = [Snapshot Index] - 12
RETURN CALCULATE ( SUM ( Sales[Units] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] > m - 12, Calendar[MonthIndex] <= m )
```

### Sales 12M vs PY %

```dax
DIVIDE ( [Sales Units 12M] - [Sales Units 12M PY], [Sales Units 12M PY] )
```

### Avg Daily Sales

```dax
DIVIDE ( [Sales Units 3M], 91 )
```

### Days of Cover

```dax
-- Stock on hand divided by average daily sales of the last 3 months
VAR u = CALCULATE ( [Stock Units], REMOVEFILTERS ( Dim_Location ) )
RETURN IF ( [Show Month], DIVIDE ( u, [Avg Daily Sales] ) )
```

## 3. Availability

Out-of-stock rate among active SKUs, inbound containers, and the stock-out risk list.

Measures in this folder: `Active SKUs`, `Out-of-Stock SKUs`, `OOS Rate`, `Inbound Units 60d`, `Inbound Containers 60d`, `Next Container ETA`, `Risk Days of Cover`, `Risk Stock Units`, `Risk Next ETA`, `Risk Monthly Sales`, `Risk Collection`, `Inbound ETA 60d`, `Inbound SKUs 60d`

### Active SKUs

```dax
-- Launched, not discontinued, and sold at least once in the last 3 months
VAR m = [Snapshot Index]
RETURN
    COUNTROWS (
        FILTER (
            VALUES ( Dim_SKU[SKU] ),
            CALCULATE ( MAX ( Dim_SKU[LaunchMonthIndex] ) ) <= m
                && CALCULATE ( MAX ( Dim_SKU[StopMonthIndex] ) ) > m
                && [Sales Units 3M] > 0
        )
    )
```

### Out-of-Stock SKUs

```dax
VAR m = [Snapshot Index]
RETURN
    COUNTROWS (
        FILTER (
            VALUES ( Dim_SKU[SKU] ),
            CALCULATE ( MAX ( Dim_SKU[LaunchMonthIndex] ) ) <= m
                && CALCULATE ( MAX ( Dim_SKU[StopMonthIndex] ) ) > m
                && [Sales Units 3M] > 0
                && CALCULATE ( SUM ( Stock[Units] ), REMOVEFILTERS ( Calendar ), REMOVEFILTERS ( Dim_Location ), Calendar[MonthIndex] = m ) = 0
        )
    ) + 0
```

### OOS Rate

```dax
IF ( [Show Month], DIVIDE ( [Out-of-Stock SKUs], [Active SKUs] ) )
```

### Inbound Units 60d

```dax
-- Units in containers arriving within 60 days after the snapshot date
VAR e = [Snapshot End Date]
RETURN CALCULATE ( SUM ( Inbound[Units] ), Inbound[ETA] > e, Inbound[ETA] <= e + 60 )
```

### Risk Days of Cover

```dax
-- Stock-out risk list: active SKUs with less than 30 days of cover
VAR d = [Days of Cover]
VAR m = [Snapshot Index]
VAR stopIdx = MAX ( Dim_SKU[StopMonthIndex] )
VAR ok = [Sales Units 3M] >= 6 && stopIdx > m
RETURN IF ( ok && ( d < 30 || ISBLANK ( d ) ), d + 0 )
```

## 4. Frozen stock

The hybrid YoY method of measuring excess inventory, SKU by SKU.

Measures in this folder: `Frozen Units`, `Frozen Value`, `Discontinued Stock Value`, `Discontinued SKUs in Stock`, `Excess Value`, `Healthy Value`, `Excess Units`, `SKUs Above Norm`, `Frozen Rate`, `Frozen Value PM`, `Frozen Rate PY`, `Frozen Rate Target`, `Frozen Rate Limit`, `Top Frozen Value`, `Top Frozen Units`, `Top Stock Units`, `Top Months of Cover`, `Top Collection`, `Top Class`

### Frozen Units

```dax
-- Hybrid YoY method, per SKU at the snapshot month m:
--   expected demand = units sold in the same upcoming period last year,
--   over the norm cover (7.5 months for A-B, 6.5 months for C-D);
--   frozen units = stock above that demand.
-- Discontinued SKUs: all remaining stock is frozen. New SKUs (< 12 months): excluded.
VAR m = [Snapshot Index]
RETURN
    IF ( [Show Month],
        SUMX (
            VALUES ( Dim_SKU[SKU] ),
            VAR n = CALCULATE ( MAX ( Dim_SKU[NormMonths] ) )
            VAR fullM = INT ( n )
            VAR frac = n - fullM
            VAR launchIdx = CALCULATE ( MAX ( Dim_SKU[LaunchMonthIndex] ) )
            VAR stopIdx = CALCULATE ( MAX ( Dim_SKU[StopMonthIndex] ) )
            VAR stock = CALCULATE ( SUM ( Stock[Units] ), REMOVEFILTERS ( Calendar ), REMOVEFILTERS ( Dim_Location ), Calendar[MonthIndex] = m )
            VAR demand =
                CALCULATE ( SUM ( Sales[Units] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] >= m - 11, Calendar[MonthIndex] <= m - 12 + fullM )
                    + frac * CALCULATE ( SUM ( Sales[Units] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] = m - 11 + fullM )
            RETURN
                SWITCH ( TRUE (),
                    stopIdx <= m, stock,
                    launchIdx > 0 && launchIdx > m - 12, 0,
                    MAX ( 0, stock - demand )
                )
        )
    )
```

### Frozen Value

```dax
VAR m = [Snapshot Index]
RETURN
    IF ( [Show Month],
        SUMX (
            VALUES ( Dim_SKU[SKU] ),
            CALCULATE ( [Frozen Units] ) * CALCULATE ( MAX ( Dim_SKU[UnitCost] ) )
        )
    )
```

### Discontinued Stock Value

```dax
VAR m = [Snapshot Index]
RETURN
    IF ( [Show Month],
        CALCULATE ( SUM ( Stock[Value] ), REMOVEFILTERS ( Calendar ), Calendar[MonthIndex] = m,
            FILTER ( Dim_SKU, Dim_SKU[StopMonthIndex] <= m ) ) + 0
    )
```

### Frozen Rate

```dax
DIVIDE ( [Frozen Value], [Stock Value] )
```

## 5. Status

Traffic-light status of each KPI against its norm: 1 = on target, 2 = watch, 3 = action needed. These drive the colors of the KPI cards.

### Status Stock Value

```dax
-- Stock should not grow faster than sales
VAR gap = [Stock Value vs PY %] - [Sales 12M vs PY %]
RETURN SWITCH ( TRUE (), ISBLANK ( [Stock Value PY] ), 0, gap <= 0.05, 1, gap <= 0.15, 2, 3 )
```

### Status Cover

```dax
VAR d = [Days of Cover]
RETURN SWITCH ( TRUE (), ISBLANK ( d ), 0, d >= 90 && d <= 120, 1, d >= 60 && d <= 150, 2, 3 )
```

### Status OOS

```dax
VAR r = [OOS Rate]
RETURN SWITCH ( TRUE (), ISBLANK ( r ), 0, r <= 0.03, 1, r <= 0.06, 2, 3 )
```

### Status Frozen

```dax
VAR r = [Frozen Rate]
RETURN SWITCH ( TRUE (), ISBLANK ( r ), 0, r <= 0.12, 1, r <= 0.18, 2, 3 )
```

### Status Neutral

```dax
0
```

## 6. Labels

Text for KPI subtitles and page headlines.

Measures in this folder: `Lbl Stock Value`, `Lbl Stock Units`, `Lbl Cover`, `Lbl OOS`, `Lbl Frozen Rate`, `Lbl Inbound`, `Lbl Frozen Value`, `Lbl Frozen Rate PY`, `Lbl Excess Units`, `Lbl Discontinued`, `Headline Stock`, `Headline Frozen`

### Lbl Cover

```dax
SWITCH ( [Status Cover], 1, "● On target", 2, "● Watch", 3, "● Action needed", "" ) & "   ·   norm 90–120 days"
```

### Headline Stock

```dax
"As of " & [Snapshot Label] & ":  stock " & FORMAT ( [Stock Value] / 1000, "$#,0" ) & "K ("
    & IF ( [Stock Value vs PY %] >= 0, "+", "−" ) & FORMAT ( ABS ( [Stock Value vs PY %] ), "0%" ) & " vs PY) while 12-month sales "
    & IF ( [Sales 12M vs PY %] >= 0, "grew ", "fell " ) & FORMAT ( ABS ( [Sales 12M vs PY %] ), "0%" )
    & "  ·  " & FORMAT ( [Days of Cover], "0" ) & " days of cover  ·  frozen " & FORMAT ( [Frozen Rate], "0%" ) & " of value"
```

## 7. Display

Values in thousands with a fixed format string, so cards and labels show `$754K` in any regional setting.

Measures in this folder: `Stock Value K`, `Frozen Value K`, `Discontinued Stock Value K`, `Healthy Value K`, `Excess Value K`, `Stock Units K`

### Stock Value K

```dax
DIVIDE ( [Stock Value], 1000 )
```
