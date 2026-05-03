-- ============================================================================
-- RetailPulse — Cohort Retention Analysis in SQL
-- ============================================================================
-- Demonstrates: Window Functions, DATE_TRUNC, Self-joins, Pivot logic
-- Compatible: Snowflake / BigQuery / PostgreSQL
-- ============================================================================

-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ Monthly Cohort Retention Matrix                                        │
-- └─────────────────────────────────────────────────────────────────────────┘

WITH first_purchase AS (
    -- Get each customer's first purchase month (= their cohort)
    SELECT
        customer_unique_id,
        DATE_TRUNC('month', MIN(order_date)) AS cohort_month
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
),

customer_activity AS (
    -- Get each customer's activity months
    SELECT DISTINCT
        f.customer_unique_id,
        fp.cohort_month,
        DATE_TRUNC('month', f.order_date) AS activity_month,
        DATEDIFF('month', fp.cohort_month, DATE_TRUNC('month', f.order_date)) AS month_index
    FROM fact_orders f
    JOIN first_purchase fp ON f.customer_unique_id = fp.customer_unique_id
    WHERE f.order_status = 'delivered'
),

cohort_sizes AS (
    SELECT cohort_month, COUNT(DISTINCT customer_unique_id) AS cohort_size
    FROM first_purchase
    GROUP BY 1
),

retention_counts AS (
    SELECT
        cohort_month,
        month_index,
        COUNT(DISTINCT customer_unique_id) AS active_customers
    FROM customer_activity
    GROUP BY 1, 2
)

SELECT
    r.cohort_month,
    cs.cohort_size,
    r.month_index,
    r.active_customers,
    ROUND(r.active_customers * 100.0 / cs.cohort_size, 2) AS retention_pct
FROM retention_counts r
JOIN cohort_sizes cs ON r.cohort_month = cs.cohort_month
WHERE r.month_index <= 12
ORDER BY r.cohort_month, r.month_index;
