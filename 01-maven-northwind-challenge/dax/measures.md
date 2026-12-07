# Key DAX measures

Measures are shown as they are in the report (May 2023). Table prefixes such as `04_order_details` follow the model's naming.

## 1. Base sales

Net sales after discount, calculated at order-line level.

```dax
01_SalesDisont =
SUMX (
    '04_order_details',
    '04_order_details'[quantity] * '04_order_details'[unitPrice] * ( 1 - '04_order_details'[discount] )
)
```

## 2. Cumulative (running total) sales

Running total up to the latest order date in the current filter context. A quarter-specific version is then created by filtering the date table.

```dax
02_Cumulative SalesbyLastDate =
CALCULATE (
    [01_SalesDisont],
    FILTER (
        ALLSELECTED ( '05_orders' ),
        '05_orders'[orderDate] <= MAX ( '05_orders'[orderDate] )
    )
)

2015_Q2_CumulativeSales =
CALCULATE ( [02_Cumulative SalesbyLastDate], '00_DateTable'[QuarterandYear] = "2015 Q2" )
```

## 3. Week-in-quarter (calculated column)

Week number counted from the start of each quarter. It lets the report put different quarters on the same X axis (week 1…14) and compare them like-for-like.

```dax
WeekNumberInQuarter =
WEEKNUM ( '00_DateTable'[Date] )
    - WEEKNUM (
        DATE (
            YEAR ( '00_DateTable'[Date] ),
            MONTH ( '00_DateTable'[Date] ) - MOD ( MONTH ( '00_DateTable'[Date] ) - 1, 3 ),
            1
        )
    ) + 1
```

## 4. Like-for-like growth vs. previous quarter

Compares the current quarter-to-date with the **same number of weeks** of Q1, not with the full Q1 total.

```dax
05_Diff2015Q2-Q1 =
VAR LastOrderDate =
    CALCULATE ( MAX ( '05_orders'[orderDate] ), REMOVEFILTERS () )
VAR WeekNumberInQuarter =
    CALCULATE (
        MAX ( '00_DateTable'[WeekNumberInQuarter] ),
        '00_DateTable'[Date] = LastOrderDate
    )
VAR SamePeriodQ1 =
    CALCULATE (
        [2015_Q1_CumulativeSales],
        '00_DateTable'[WeekNumberInQuarter] <= WeekNumberInQuarter
    )
VAR Actuals = [2015_Q2_CumulativeSales]
RETURN
    ( Actuals - SamePeriodQ1 ) / SamePeriodQ1
```

The same pattern is used to compare against Q2 2014 and against the forecast.

## 5. Forecast and rolling ("actual") forecast

```dax
03_Forecast = SUMX ( '08_Forecast_Year', '08_Forecast_Year'[Forecast] )

04_CumulativeForecast =
CALCULATE (
    [03_Forecast],
    FILTER ( ALLSELECTED ( '00_DateTable' ), '00_DateTable'[Date] <= MAX ( '00_DateTable'[Date] ) )
)

-- Actual sales so far + original forecast for the weeks that have not happened yet
05_RemForec2 =
VAR LastOrderDate =
    CALCULATE ( MAX ( '05_orders'[orderDate] ), REMOVEFILTERS () )
VAR LastOrderWeek = WEEKNUM ( LastOrderDate )
VAR RemainingForecast =
    CALCULATE (
        [03_Forecast],
        WEEKNUM ( '08_Forecast_Year'[OrderDate] ) > LastOrderWeek
    )
VAR Actuals = [01_SalesDisont]
RETURN
    RemainingForecast + Actuals
```

## 6. Goal line and distance to goal

The goal is the full original Q2 forecast, shown as a flat line on the chart.

```dax
11GoalLine = CALCULATE ( [2015_Q2_ForecastCumul], REMOVEFILTERS () )

08_ToGoal = [11GoalLine] - [2015_Q2_CumulativeSales]

05_Diff2015Q2-REmForec =
( [2015_Q2_RemForecastCumul2] - [11GoalLine] ) / [11GoalLine]
```

## 7. Report "today" and days left in quarter

```dax
01_LastOrderDate = LASTDATE ( '05_orders'[orderDate] )
02_DayOfReport   = [01_LastOrderDate] + 1
04_DaysLeft      = DATEDIFF ( [02_DayOfReport], DATE ( 2015, 6, 30 ), DAY )
```

## 8. Add / Hide toggles

Each comparison line has its own disconnected table with the values `Add` / `Hide`, shown as a radio-button slicer. The measures return a value only when `Add` is selected. `UNICHAR` draws the ▲ / ▼ arrow.

```dax
06_SwitchDiffQ1_2015 =
VAR Result =
    IF ( SELECTEDVALUE ( SwichTableQ1_2015[Value] ) = "Add", [05_Diff2015Q2-Q1], " " )
RETURN
    FORMAT ( Result, "0%" )

07_ArrowDiffQ1_2015 =
VAR Arrow = IF ( [05_Diff2015Q2-Q1] > 0, UNICHAR ( 11165 ), UNICHAR ( 11167 ) )
RETURN
    IF ( SELECTEDVALUE ( SwichTableQ1_2015[Value] ) = "Add", Arrow, " " )
```

## 9. Dynamic Top N

`TopNTable` holds the options Top 3 / Top 5 / Top 10. Items outside the selected rank return BLANK and drop off the chart.

```dax
00_RankCust = RANKX ( ALL ( '02_customers'[companyName] ), [01_SalesDisont], , DESC )

01_SelectedValue =
IF (
    HASONEVALUE ( TopNTable[TopN] ),
    VALUES ( TopNTable[Value] ),
    MAXX ( VALUES ( '02_customers'[companyName] ), [00_RankCust] )
)

02_CustomerRankSelected =
IF ( [00_RankCust] <= [01_SelectedValue], [01_SalesDisont] )
```

## 10. Shipping

```dax
SumFreight       = SUMX ( '05_orders', '05_orders'[freight] )
AVGShip          = [SumFreight] / [OrdersQ2_2015]
01AVG_FR_USA     = CALCULATE ( [AVGShip], '03_employees'[country] = "USA" )
02_OrdersNotShip = [Orders] - CALCULATE ( [Orders], '05_orders'[shippedDate] )
```
