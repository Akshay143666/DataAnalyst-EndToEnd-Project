-- ============================================================================
-- RetailPulse — Business KPI Queries
-- ============================================================================
-- Demonstrates: Aggregations, Window Functions, CTEs, CASE WHEN, Date math
-- Compatible: Snowflake / BigQuery / PostgreSQL
-- ============================================================================

-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 1. EXECUTIVE KPI DASHBOARD METRICS                                     │
-- └─────────────────────────────────────────────────────────────────────────┘

WITH monthly_metrics AS (
    SELECT
        DATE_TRUNC('month', order_date) AS month,
        COUNT(DISTINCT order_id) AS total_orders,
        COUNT(DISTINCT customer_unique_id) AS total_customers,
        SUM(total_value) AS total_revenue,
        AVG(total_value) AS avg_order_value,
        AVG(review_score) AS avg_review_score,
        AVG(delivery_days) AS avg_delivery_days,
        SUM(CASE WHEN is_late_delivery = 1 THEN 1 ELSE 0 END)::FLOAT
            / NULLIF(COUNT(*), 0) * 100 AS late_delivery_pct
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
),
with_growth AS (
    SELECT *,
        LAG(total_revenue) OVER (ORDER BY month) AS prev_month_revenue,
        ROUND(
            (total_revenue - LAG(total_revenue) OVER (ORDER BY month))
            / NULLIF(LAG(total_revenue) OVER (ORDER BY month), 0) * 100, 2
        ) AS revenue_mom_growth_pct
    FROM monthly_metrics
)
SELECT * FROM with_growth ORDER BY month;


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 2. REVENUE BY PRODUCT CATEGORY (Top 20)                                │
-- └─────────────────────────────────────────────────────────────────────────┘

SELECT
    p.product_category_eng AS category,
    COUNT(DISTINCT f.order_id) AS orders,
    SUM(f.total_value) AS revenue,
    AVG(f.price) AS avg_price,
    AVG(f.review_score) AS avg_review,
    ROUND(SUM(f.total_value) / SUM(SUM(f.total_value)) OVER () * 100, 2) AS revenue_share_pct
FROM fact_orders f
JOIN dim_products p ON f.product_id = p.product_id
WHERE f.order_status = 'delivered'
GROUP BY 1
ORDER BY revenue DESC
LIMIT 20;


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 3. CUSTOMER LIFETIME VALUE (CLV)                                       │
-- └─────────────────────────────────────────────────────────────────────────┘

WITH customer_metrics AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS total_orders,
        SUM(total_value) AS lifetime_revenue,
        MIN(order_date) AS first_order,
        MAX(order_date) AS last_order,
        DATEDIFF('day', MIN(order_date), MAX(order_date)) AS customer_lifespan_days,
        AVG(review_score) AS avg_satisfaction
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
)
SELECT
    CASE
        WHEN lifetime_revenue >= 500 THEN 'High Value (500+)'
        WHEN lifetime_revenue >= 200 THEN 'Medium Value (200-500)'
        ELSE 'Low Value (<200)'
    END AS clv_tier,
    COUNT(*) AS customers,
    ROUND(AVG(lifetime_revenue), 2) AS avg_clv,
    ROUND(AVG(total_orders), 2) AS avg_orders,
    ROUND(AVG(avg_satisfaction), 2) AS avg_satisfaction,
    SUM(lifetime_revenue) AS total_tier_revenue
FROM customer_metrics
GROUP BY 1
ORDER BY avg_clv DESC;


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 4. SELLER PERFORMANCE SCORECARD                                        │
-- └─────────────────────────────────────────────────────────────────────────┘

SELECT
    f.seller_id,
    s.seller_city,
    s.seller_state,
    COUNT(DISTINCT f.order_id) AS orders_fulfilled,
    SUM(f.total_value) AS total_revenue,
    AVG(f.review_score) AS avg_review,
    AVG(f.delivery_days) AS avg_delivery_days,
    ROUND(AVG(CASE WHEN f.is_late_delivery = 1 THEN 1.0 ELSE 0.0 END) * 100, 2) AS late_pct,
    -- Performance score (composite)
    ROUND(
        (AVG(f.review_score) / 5.0 * 40) +                    -- 40% satisfaction
        ((1 - AVG(CASE WHEN f.is_late_delivery=1 THEN 1.0 ELSE 0.0 END)) * 30) + -- 30% on-time
        (LEAST(COUNT(DISTINCT f.order_id), 100) / 100.0 * 30)  -- 30% volume
    , 2) AS performance_score
FROM fact_orders f
JOIN dim_sellers s ON f.seller_id = s.seller_id
WHERE f.order_status = 'delivered'
GROUP BY 1, 2, 3
HAVING COUNT(DISTINCT f.order_id) >= 10
ORDER BY performance_score DESC
LIMIT 20;


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 5. REPEAT PURCHASE RATE & CUSTOMER ACQUISITION                         │
-- └─────────────────────────────────────────────────────────────────────────┘

WITH customer_orders AS (
    SELECT
        customer_unique_id,
        COUNT(DISTINCT order_id) AS order_count,
        MIN(order_date) AS first_order_date
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
),
monthly_acquisition AS (
    SELECT
        DATE_TRUNC('month', first_order_date) AS cohort_month,
        COUNT(*) AS new_customers,
        SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END) AS repeat_customers,
        ROUND(
            SUM(CASE WHEN order_count > 1 THEN 1.0 ELSE 0.0 END) / COUNT(*) * 100, 2
        ) AS repeat_rate_pct
    FROM customer_orders
    GROUP BY 1
)
SELECT * FROM monthly_acquisition ORDER BY cohort_month;


-- ┌─────────────────────────────────────────────────────────────────────────┐
-- │ 6. DELIVERY PERFORMANCE BY STATE                                       │
-- └─────────────────────────────────────────────────────────────────────────┘

SELECT
    c.customer_state,
    COUNT(DISTINCT f.order_id) AS orders,
    ROUND(AVG(f.delivery_days), 1) AS avg_delivery_days,
    ROUND(PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY f.delivery_days), 1) AS median_delivery_days,
    ROUND(AVG(CASE WHEN f.is_late_delivery=1 THEN 100.0 ELSE 0.0 END), 1) AS late_delivery_pct,
    ROUND(AVG(f.review_score), 2) AS avg_review
FROM fact_orders f
JOIN dim_customers c ON f.customer_unique_id = c.customer_unique_id
WHERE f.order_status = 'delivered' AND f.delivery_days IS NOT NULL
GROUP BY 1
HAVING COUNT(DISTINCT f.order_id) >= 50
ORDER BY late_delivery_pct DESC;
