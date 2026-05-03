-- ============================================================================
-- RetailPulse — SQL Schema (Star Schema Design)
-- ============================================================================
-- Compatible with: Snowflake, BigQuery, PostgreSQL, MySQL
-- Demonstrates: Star schema modeling, data warehouse design
-- ============================================================================

-- ── Dimension Tables ─────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS dim_customers (
    customer_unique_id  VARCHAR(50) PRIMARY KEY,
    customer_city       VARCHAR(100),
    customer_state      VARCHAR(5),
    customer_zip_prefix INT
);

CREATE TABLE IF NOT EXISTS dim_products (
    product_id              VARCHAR(50) PRIMARY KEY,
    product_category        VARCHAR(100),
    product_category_eng    VARCHAR(100),
    product_weight_g        INT,
    product_length_cm       INT,
    product_height_cm       INT,
    product_width_cm        INT,
    product_photos_qty      INT
);

CREATE TABLE IF NOT EXISTS dim_sellers (
    seller_id           VARCHAR(50) PRIMARY KEY,
    seller_city         VARCHAR(100),
    seller_state        VARCHAR(5),
    seller_zip_prefix   INT
);

CREATE TABLE IF NOT EXISTS dim_dates (
    date_key            DATE PRIMARY KEY,
    year                INT,
    quarter             INT,
    month               INT,
    month_name          VARCHAR(20),
    week_of_year        INT,
    day_of_week         INT,
    day_name            VARCHAR(15),
    is_weekend          BOOLEAN
);

-- ── Fact Table ───────────────────────────────────────────────────────────────

CREATE TABLE IF NOT EXISTS fact_orders (
    order_id                VARCHAR(50),
    order_item_id           INT,
    customer_unique_id      VARCHAR(50) REFERENCES dim_customers(customer_unique_id),
    product_id              VARCHAR(50) REFERENCES dim_products(product_id),
    seller_id               VARCHAR(50) REFERENCES dim_sellers(seller_id),
    order_date              DATE REFERENCES dim_dates(date_key),
    order_status            VARCHAR(20),
    price                   DECIMAL(10,2),
    freight_value           DECIMAL(10,2),
    total_value             DECIMAL(10,2),  -- price + freight
    payment_type            VARCHAR(30),
    payment_installments    INT,
    payment_value           DECIMAL(10,2),
    review_score            INT,
    delivery_days           DECIMAL(5,1),
    is_late_delivery        INT,
    estimated_delivery_date DATE,
    actual_delivery_date    DATE,
    PRIMARY KEY (order_id, order_item_id)
);
