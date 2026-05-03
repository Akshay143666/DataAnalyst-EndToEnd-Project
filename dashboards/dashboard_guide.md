# 📊 Power BI Dashboard Design Guide

## RetailPulse — 3-Page Dashboard Blueprint

This guide provides the complete blueprint to recreate the RetailPulse dashboard in Power BI Desktop.

---

## Data Model (Star Schema)

```
                    ┌──────────────┐
                    │  dim_dates   │
                    └──────┬───────┘
                           │
┌──────────────┐    ┌──────┴───────┐    ┌──────────────┐
│dim_customers │────│ fact_orders  │────│ dim_products  │
└──────────────┘    └──────┬───────┘    └──────────────┘
                           │
                    ┌──────┴───────┐
                    │ dim_sellers  │
                    └──────────────┘
```

**Import**: Use `data/processed/retail_pulse_clean.csv` as the primary data source.

---

## Page 1: Executive Overview

### DAX Measures

```dax
Total Revenue = 
SUMX(fact_orders, fact_orders[price] + fact_orders[freight_value])

Total Orders = DISTINCTCOUNT(fact_orders[order_id])

Unique Customers = DISTINCTCOUNT(fact_orders[customer_unique_id])

AOV = DIVIDE([Total Revenue], [Total Orders], 0)

Revenue MoM % = 
VAR CurrentMonth = [Total Revenue]
VAR PreviousMonth = CALCULATE([Total Revenue], DATEADD(dim_dates[date_key], -1, MONTH))
RETURN DIVIDE(CurrentMonth - PreviousMonth, PreviousMonth, 0)

Avg Review Score = AVERAGE(fact_orders[review_score])
```

### Visuals Layout
| Visual | Type | Fields |
|--------|------|--------|
| Revenue KPI Card | Card | [Total Revenue] |
| Orders KPI Card | Card | [Total Orders] |
| Customers KPI Card | Card | [Unique Customers] |
| AOV KPI Card | Card | [AOV] |
| Monthly Revenue Trend | Line + Bar Combo | Axis: Month, Values: Revenue + Orders |
| Top Categories | Horizontal Bar | Category vs Revenue |
| Revenue by State | Filled Map or Bar | State vs Revenue |
| Payment Distribution | Donut Chart | Payment Type vs Count |

### Slicers
- Date Range (Between slicer)
- Customer State (Dropdown)
- Product Category (Dropdown)
- Order Status (Single select)

---

## Page 2: Customer Intelligence

### DAX Measures

```dax
Repeat Customer Rate = 
VAR RepeatCustomers = 
    COUNTROWS(FILTER(
        SUMMARIZE(fact_orders, fact_orders[customer_unique_id], "OrderCount", DISTINCTCOUNT(fact_orders[order_id])),
        [OrderCount] > 1
    ))
VAR TotalCustomers = DISTINCTCOUNT(fact_orders[customer_unique_id])
RETURN DIVIDE(RepeatCustomers, TotalCustomers, 0)

Customer LTV = 
AVERAGEX(
    SUMMARIZE(fact_orders, fact_orders[customer_unique_id], "LTV", [Total Revenue]),
    [LTV]
)
```

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| RFM Segments | Donut/Treemap | Segment vs Customer Count |
| Revenue by Segment | Bar Chart | Segment vs Total Revenue |
| Customer Scatter | Scatter Plot | X: Recency, Y: Monetary, Color: Segment |
| Segment Table | Matrix | Segment, Avg R/F/M, Revenue |

**Data Source**: Import `data/processed/rfm_segments.csv` as additional table.

---

## Page 3: Operations & Delivery

### DAX Measures

```dax
Late Delivery Rate = 
DIVIDE(
    CALCULATE(COUNTROWS(fact_orders), fact_orders[is_late_delivery] = 1),
    COUNTROWS(fact_orders),
    0
)

Avg Delivery Days = AVERAGE(fact_orders[delivery_days])

On-Time Rate = 1 - [Late Delivery Rate]
```

### Visuals
| Visual | Type | Fields |
|--------|------|--------|
| Delivery KPI Gauge | Gauge | [On-Time Rate], Target: 95% |
| Late Rate by State | Map/Bar | State vs Late % |
| Delivery vs Satisfaction | Clustered Bar | Delivery Bucket vs Avg Review |
| Monthly Late Trend | Line Chart | Month vs Late Rate |
| Seller Scorecard | Table | Top sellers with performance metrics |

---

## Theme Colors

```json
{
    "name": "RetailPulse",
    "dataColors": ["#2E86AB", "#A23B72", "#F18F01", "#C73E1D", "#44BBA4",
                    "#E94F37", "#393E41", "#8E9AAF", "#6C5B7B", "#3B1F2B"],
    "background": "#0E1117",
    "foreground": "#CCD6F6",
    "tableAccent": "#2E86AB"
}
```

Save as `RetailPulse_Theme.json` and import via View > Themes > Browse for themes.

---

## Cloud Deployment Notes

### Snowflake Integration
- Use **Snowflake connector** in Power BI to connect directly
- SQL views from `sql/03_kpi_queries.sql` can be used as data sources
- Supports DirectQuery for real-time dashboards

### Azure / Power BI Service
- Publish to Power BI Service for sharing
- Set up **scheduled refresh** if connecting to cloud data warehouse
- Configure **Row-Level Security (RLS)** by state or seller for multi-tenant access
