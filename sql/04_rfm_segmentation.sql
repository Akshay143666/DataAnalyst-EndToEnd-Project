-- ============================================================================
-- RetailPulse — RFM Segmentation in SQL
-- ============================================================================
-- Demonstrates: Window Functions, NTILE, CTEs, CASE WHEN
-- Compatible: Snowflake / BigQuery / PostgreSQL
-- ============================================================================

WITH rfm_base AS (
    SELECT
        customer_unique_id,
        DATEDIFF('day', MAX(order_date), CURRENT_DATE()) AS recency,
        COUNT(DISTINCT order_id) AS frequency,
        SUM(total_value) AS monetary
    FROM fact_orders
    WHERE order_status = 'delivered'
    GROUP BY 1
),

rfm_scored AS (
    SELECT *,
        -- Recency: lower = better, so reverse (5 = most recent)
        NTILE(5) OVER (ORDER BY recency DESC) AS r_score,
        NTILE(5) OVER (ORDER BY frequency ASC) AS f_score,
        NTILE(5) OVER (ORDER BY monetary ASC) AS m_score
    FROM rfm_base
),

rfm_segmented AS (
    SELECT *,
        r_score * 100 + f_score * 10 + m_score AS rfm_combined,
        CASE
            WHEN r_score >= 4 AND f_score >= 4 AND m_score >= 4 THEN 'Champions'
            WHEN r_score >= 3 AND f_score >= 3 AND m_score >= 3 THEN 'Loyal Customers'
            WHEN r_score >= 4 AND f_score <= 2                  THEN 'New Customers'
            WHEN r_score >= 3 AND m_score >= 2                  THEN 'Potential Loyalists'
            WHEN r_score <= 2 AND f_score >= 3 AND m_score >= 3 THEN 'At Risk'
            WHEN r_score <= 2 AND f_score >= 4                  THEN 'Cant Lose Them'
            WHEN r_score <= 2 AND f_score <= 2 AND m_score <= 2 THEN 'Lost'
            WHEN r_score = 3  AND f_score <= 2                  THEN 'About to Sleep'
            WHEN r_score <= 2 AND f_score <= 2 AND m_score >= 3 THEN 'Hibernating'
            ELSE 'Need Attention'
        END AS segment
    FROM rfm_scored
)

-- Segment Summary
SELECT
    segment,
    COUNT(*) AS customers,
    ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 1) AS pct,
    ROUND(AVG(recency), 0) AS avg_recency,
    ROUND(AVG(frequency), 1) AS avg_frequency,
    ROUND(AVG(monetary), 2) AS avg_monetary,
    ROUND(SUM(monetary), 2) AS total_revenue
FROM rfm_segmented
GROUP BY 1
ORDER BY total_revenue DESC;
