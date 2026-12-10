# DAX — Nordhaven Home delivery SLA dashboard

The logic is split in two layers:

1. **Calculated columns on `Parcels`** do the per-parcel work once at refresh: estimated pickup time, business-day durations, the delivery norm and the on-time status.
2. **45 measures** in a `_Measures` table aggregate those columns for the report.

## Calculated columns (table `Parcels`)

### PickupEstimated

```dax
-- No pickup scan (3PL warehouses): assume pickup at 16:30 on the next possible business day.
-- Label on a business day before 16:30 -> same day; after 16:30 -> next business day; weekend -> Monday.
VAR L = Parcels[LabelCreated]
VAR LDate = DATE ( YEAR ( L ), MONTH ( L ), DAY ( L ) )
VAR LTime = CONVERT ( L - LDate, DOUBLE )
VAR Cut = TIME ( 16, 30, 0 )
VAR WD = WEEKDAY ( LDate, 2 )
VAR PickupDate =
    SWITCH ( TRUE (),
        WD = 6, LDate + 2,
        WD = 7, LDate + 1,
        LTime <= CONVERT ( Cut, DOUBLE ), LDate,
        WD = 5, LDate + 3,
        LDate + 1
    )
RETURN PickupDate + Cut
```

### PickupTime

```dax
IF ( ISBLANK ( Parcels[PickupScan] ), Parcels[PickupEstimated], Parcels[PickupScan] )
```

### PickupSource

```dax
IF ( ISBLANK ( Parcels[PickupScan] ), "Estimated", "Scan" )
```

### NormDays

```dax
LOOKUPVALUE ( Delivery_Norms[NormDays], Delivery_Norms[State], Parcels[DestState], Delivery_Norms[Warehouse], Parcels[Warehouse] )
```

### DaysLabelToPickup

```dax
VAR S = Parcels[LabelCreated]
VAR E = Parcels[PickupTime]
RETURN
    IF ( ISBLANK ( S ) || ISBLANK ( E ), BLANK (),
        VAR SD = DATE ( YEAR ( S ), MONTH ( S ), DAY ( S ) )
        VAR ED = DATE ( YEAR ( E ), MONTH ( E ), DAY ( E ) )
        VAR SF = CONVERT ( S - SD, DOUBLE )
        VAR EF = CONVERT ( E - ED, DOUBLE )
        VAR EndIsSaturday = WEEKDAY ( ED, 2 ) = 6
        VAR WorkDays =
            COUNTROWS (
                FILTER (
                    CALENDAR ( SD, ED ),
                    IF ( EndIsSaturday, WEEKDAY ( [Date], 2 ) <> 7, WEEKDAY ( [Date], 2 ) < 6 )
                )
            )
        RETURN WorkDays - 1 - SF + EF
    )
```

### DaysPickupToDelivery

```dax
VAR S = Parcels[PickupTime]
VAR E = Parcels[Delivered]
RETURN
    IF ( ISBLANK ( S ) || ISBLANK ( E ), BLANK (),
        VAR SD = DATE ( YEAR ( S ), MONTH ( S ), DAY ( S ) )
        VAR ED = DATE ( YEAR ( E ), MONTH ( E ), DAY ( E ) )
        VAR SF = CONVERT ( S - SD, DOUBLE )
        VAR EF = CONVERT ( E - ED, DOUBLE )
        VAR EndIsSaturday = WEEKDAY ( ED, 2 ) = 6
        VAR WorkDays =
            COUNTROWS (
                FILTER (
                    CALENDAR ( SD, ED ),
                    IF ( EndIsSaturday, WEEKDAY ( [Date], 2 ) <> 7, WEEKDAY ( [Date], 2 ) < 6 )
                )
            )
        RETURN WorkDays - 1 - SF + EF
    )
```

### DaysLabelToDelivery

```dax
VAR S = Parcels[LabelCreated]
VAR E = Parcels[Delivered]
RETURN
    IF ( ISBLANK ( S ) || ISBLANK ( E ), BLANK (),
        VAR SD = DATE ( YEAR ( S ), MONTH ( S ), DAY ( S ) )
        VAR ED = DATE ( YEAR ( E ), MONTH ( E ), DAY ( E ) )
        VAR SF = CONVERT ( S - SD, DOUBLE )
        VAR EF = CONVERT ( E - ED, DOUBLE )
        VAR EndIsSaturday = WEEKDAY ( ED, 2 ) = 6
        VAR WorkDays =
            COUNTROWS (
                FILTER (
                    CALENDAR ( SD, ED ),
                    IF ( EndIsSaturday, WEEKDAY ( [Date], 2 ) <> 7, WEEKDAY ( [Date], 2 ) < 6 )
                )
            )
        RETURN WorkDays - 1 - SF + EF
    )
```

### DeliveryStatus

```dax
-- Late = more than half a business day over the norm for the destination state
IF ( ISBLANK ( Parcels[Delivered] ), "In transit",
    IF ( Parcels[DaysPickupToDelivery] - Parcels[NormDays] >= 0.5, "Late", "On time" ) )
```

### PickupStatus

```dax
IF ( Parcels[DaysLabelToPickup] >= 1, "Late", "On time" )
```

### DaysLate

```dax
IF ( Parcels[DeliveryStatus] = "Late", Parcels[DaysPickupToDelivery] - Parcels[NormDays] )
```

### VsNormSort

```dax
VAR d = Parcels[DaysPickupToDelivery] - Parcels[NormDays]
RETURN IF ( ISBLANK ( Parcels[Delivered] ), BLANK (),
    SWITCH ( TRUE (), d < -0.5, 1, d < 0.5, 2, d < 1.5, 3, d < 2.5, 4, 5 ) )
```

### VsNorm

```dax
SWITCH ( Parcels[VsNormSort], 1, "Early", 2, "On norm", 3, "+1 day", 4, "+2 days", 5, "+3 days or more" )
```

### LabelWeekdayNo

```dax
WEEKDAY ( Parcels[LabelCreated], 2 )
```

### LabelWeekday

```dax
FORMAT ( Parcels[LabelCreated], "ddd" )
```

### LabelSlot

```dax
IF ( Parcels[LabelWeekdayNo] >= 6, "Weekend",
    IF ( CONVERT ( Parcels[LabelCreated] - INT ( Parcels[LabelCreated] ), DOUBLE ) <= CONVERT ( TIME ( 16, 30, 0 ), DOUBLE ),
        "Before 16:30", "After 16:30" ) )
```

## Measures

### Folder 1. Volume

#### Parcels

```dax
COUNTROWS ( Parcels )
```

#### Delivered Parcels

```dax
CALCULATE ( [Parcels], Parcels[DeliveryStatus] <> "In transit" )
```

#### In Transit

```dax
CALCULATE ( [Parcels], Parcels[DeliveryStatus] = "In transit" ) + 0
```

#### On-time Deliveries

```dax
CALCULATE ( [Parcels], Parcels[DeliveryStatus] = "On time" )
```

#### Late Deliveries

```dax
CALCULATE ( [Parcels], Parcels[DeliveryStatus] = "Late" ) + 0
```

### Folder 2. SLA

#### On-time %

```dax
DIVIDE ( [On-time Deliveries], [Delivered Parcels] )
```

#### Late %

```dax
DIVIDE ( [Late Deliveries], [Delivered Parcels] )
```

#### On-time Target

```dax
IF ( NOT ISBLANK ( [On-time %] ), 0.9 )
```

#### Pickup On-time %

```dax
DIVIDE ( CALCULATE ( [Parcels], Parcels[PickupStatus] = "On time" ), [Parcels] )
```

#### Estimated Pickup %

```dax
DIVIDE ( CALCULATE ( [Parcels], Parcels[PickupSource] = "Estimated" ), [Parcels] )
```

#### Avg Days Label to Pickup

```dax
AVERAGE ( Parcels[DaysLabelToPickup] )
```

#### Avg Days Pickup to Delivery

```dax
AVERAGE ( Parcels[DaysPickupToDelivery] )
```

#### Avg Days Label to Delivery

```dax
AVERAGE ( Parcels[DaysLabelToDelivery] )
```

#### Avg Norm Days

```dax
CALCULATE ( AVERAGE ( Parcels[NormDays] ), Parcels[DeliveryStatus] <> "In transit" )
```

#### Avg Days Late

```dax
AVERAGE ( Parcels[DaysLate] )
```

#### Late % Peak Weeks

```dax
-- Black Friday / Cyber Monday period
CALCULATE ( [Late %], KEEPFILTERS ( Calendar[Date] >= DATE ( 2026, 11, 20 ) ) )
```

#### On-time % Weekly

```dax
-- complete weeks only: parcels labelled in the last days are mostly still in transit
IF ( MAX ( Calendar[Week] ) <= DATE ( 2026, 11, 30 ), [On-time %] )
```

#### On-time Target Weekly

```dax
IF ( NOT ISBLANK ( [On-time % Weekly] ), 0.9 )
```

### Folder 3. Status

#### Status On-time

```dax
VAR r = [On-time %]
RETURN SWITCH ( TRUE (), ISBLANK ( r ), 0, r >= 0.9, 1, r >= 0.8, 2, 3 )
```

#### Status Pickup

```dax
VAR r = [Pickup On-time %]
RETURN SWITCH ( TRUE (), ISBLANK ( r ), 0, r >= 0.98, 1, r >= 0.95, 2, 3 )
```

#### Status Transit

```dax
-- average transit vs average norm of the same parcels
VAR gap = CALCULATE ( [Avg Days Pickup to Delivery], Parcels[DeliveryStatus] <> "In transit" ) - [Avg Norm Days]
RETURN SWITCH ( TRUE (), ISBLANK ( [Avg Norm Days] ), 0, gap <= 0, 1, gap <= 0.3, 2, 3 )
```

#### Status Neutral

```dax
0
```

#### Band On-time

```dax
-- color band for the state map and bars: 1 >= 90%, 2 85-90%, 3 80-85%, 4 < 80%
VAR r = [On-time %]
RETURN SWITCH ( TRUE (), ISBLANK ( r ), 0, r >= 0.9, 1, r >= 0.85, 2, r >= 0.8, 3, 4 )
```

#### Band Late %

```dax
VAR r = [Late %]
RETURN SWITCH ( TRUE (), ISBLANK ( r ), 0, r <= 0.10, 1, r <= 0.15, 2, r <= 0.20, 3, 4 )
```

#### Band Vs Norm

```dax
SWITCH ( SELECTEDVALUE ( Parcels[VsNormSort] ), 1, 1, 2, 1, 3, 3, 4, 4, 5, 4, 0 )
```

### Folder 4. Labels

Measures in this folder: `Lbl On-time`, `Lbl Transit`, `Lbl Pickup`, `Lbl Late`, `Lbl Parcels`, `Lbl Peak`, `Worst Warehouse`, `Worst State`, `Headline`, `Headline Late`

#### Lbl On-time

```dax
SWITCH ( [Status On-time], 1, "● On target", 2, "● Watch", 3, "● Action needed", "" ) & "   ·   target 90%"
```

#### Worst Warehouse

```dax
VAR t = FILTER ( ADDCOLUMNS ( VALUES ( Dim_Warehouse[Warehouse] ), "@late", [Late %], "@n", [Delivered Parcels] ), [@n] >= 30 )
VAR top1 = TOPN ( 1, t, [@late], DESC )
RETURN MAXX ( top1, Dim_Warehouse[Warehouse] & ":  " & FORMAT ( [@late], "0%" ) & " late" )
```

#### Headline

```dax
FORMAT ( [Parcels], "#,0" ) & " parcels  ·  " & FORMAT ( [On-time %], "0.0%" ) & " delivered on time (target 90%)  ·  "
    & FORMAT ( [Avg Days Label to Delivery], "0.0" ) & " business days from label to door"
```

### Folder 5. Map

#### Tile Label

```dax
-- one cell of the tile grid map: state code and on-time share
VAR st = SELECTEDVALUE ( Dim_State[State] )
RETURN IF ( NOT ISBLANK ( st ), st & "  " & IF ( ISBLANK ( [On-time %] ), "–", FORMAT ( [On-time %], "0%" ) ) )
```

#### Tile Band

```dax
-- empty cells of the tile grid stay white (9); states without deliveries are grey (0)
IF ( ISBLANK ( SELECTEDVALUE ( Dim_State[State] ) ), 9, [Band On-time] )
```

### Folder 6. Late list

Measures in this folder: `L Warehouse`, `L State`, `L Label`, `L Pickup`, `L Delivered`, `L Norm`, `L Transit`, `L Days Late`

#### L Pickup

```dax
IF ( [Late Deliveries] > 0, FORMAT ( MAX ( Parcels[PickupTime] ), "yyyy-mm-dd hh:nn" ) & IF ( SELECTEDVALUE ( Parcels[PickupSource] ) = "Estimated", "  (est.)" ) )
```

#### L Days Late

```dax
IF ( [Late Deliveries] > 0, MAX ( Parcels[DaysLate] ) )
```
