-- ============================================================================
-- RetailPulse — Data Cleaning & Transformation Queries
-- ============================================================================
-- Demonstrates: CTEs, CASE WHEN, Window Functions, COALESCE, Type Casting
-- Compatible: Snowflake / BigQuery / PostgreSQL (with minor syntax tweaks)
-- ============================================================================

-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 1. Identify and Handle Duplicate Orders                                │
-- └─────────────────────────────────────────────────────────────────────────┘

WITH ranked_orders AS (
    SELECT *,
        ROW_NUMBER() OVER (
            PARTITION BY order_id, product_id
            ORDER BY order_item_id
        ) AS rn
    FROM fact_orders
)
SELECT * FROM ranked_orders WHERE rn > 1;
-- DELETE FROM ranked_orders WHERE rn > 1;  -- Uncomment to remove duplicates


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 2. Handle Missing Values                                               │
-- └─────────────────────────────────────────────────────────────────────────┘

-- Fill missing delivery days with median (Snowflake syntax)
UPDATE fact_orders
SET delivery_days = (
    SELECT PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY delivery_days)
    FROM fact_orders
    WHERE delivery_days IS NOT NULL
)
WHERE delivery_days IS NULL
  AND order_status = 'delivered';


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 3. Standardize and Clean Text Fields                                   │
-- └─────────────────────────────────────────────────────────────────────────┘

-- Snowflake: INITCAP for proper case
UPDATE dim_customers
SET customer_city = INITCAP(TRIM(LOWER(customer_city)));

UPDATE dim_sellers
SET seller_city = INITCAP(TRIM(LOWER(seller_city)));


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 4. Add Computed Columns via View                                       │
-- └─────────────────────────────────────────────────────────────────────────┘

CREATE OR REPLACE VIEW vw_orders_enriched AS
SELECT
    f.*,
    d.year AS order_year,
    d.month AS order_month,
    d.month_name,
    d.day_name AS order_day,
    d.is_weekend,
    d.quarter AS order_quarter,
    p.product_category_eng,
    c.customer_city,
    c.customer_state,
    s.seller_city,
    s.seller_state,

    -- Derived metrics
    CASE
        WHEN f.total_value > 0 THEN ROUND(f.freight_value / f.total_value, 4)
        ELSE 0
    END AS freight_ratio,

    CASE
        WHEN f.delivery_days <= 7 THEN 'Fast (0-7 days)'
        WHEN f.delivery_days <= 14 THEN 'Normal (8-14 days)'
        WHEN f.delivery_days <= 21 THEN 'Slow (15-21 days)'
        ELSE 'Very Slow (21+ days)'
    END AS delivery_bucket,

    CASE
        WHEN f.review_score >= 4 THEN 'Promoter'
        WHEN f.review_score = 3 THEN 'Passive'
        ELSE 'Detractor'
    END AS nps_category

FROM fact_orders f
LEFT JOIN dim_dates d ON f.order_date = d.date_key
LEFT JOIN dim_products p ON f.product_id = p.product_id
LEFT JOIN dim_customers c ON f.customer_unique_id = c.customer_unique_id
LEFT JOIN dim_sellers s ON f.seller_id = s.seller_id;


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 5. Outlier Detection using IQR                                         │
-- └─────────────────────────────────────────────────────────────────────────┘

WITH price_stats AS (
    SELECT
        PERCENTILE_CONT(0.25) WITHIN GROUP (ORDER BY price) AS q1,
        PERCENTILE_CONT(0.75) WITHIN GROUP (ORDER BY price) AS q3
    FROM fact_orders
),
bounds AS (
    SELECT q1, q3, (q3 - q1) AS iqr,
           q1 - 1.5 * (q3 - q1) AS lower_bound,
           q3 + 3.0 * (q3 - q1) AS upper_bound
    FROM price_stats
)
SELECT
    f.order_id, f.price,
    CASE WHEN f.price > b.upper_bound THEN 1 ELSE 0 END AS is_outlier
FROM fact_orders f
CROSS JOIN bounds b
WHERE f.price > b.upper_bound
ORDER BY f.price DESC;
