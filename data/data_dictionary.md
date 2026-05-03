# 📚 Data Dictionary — Olist Brazilian E-Commerce Dataset

## Overview
This dataset contains information about **99,441 orders** made at the Olist Store marketplace in Brazil from **2016 to 2018**. It covers multiple dimensions of the e-commerce pipeline: customers, orders, items, payments, reviews, sellers, products, and geolocation.

**Source**: [Kaggle - Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce)

---

## Entity Relationship Diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--|{ ORDER_ITEMS : contains
    ORDERS ||--|{ ORDER_PAYMENTS : paid_via
    ORDERS ||--o| ORDER_REVIEWS : reviewed_in
    ORDER_ITEMS }o--|| PRODUCTS : references
    ORDER_ITEMS }o--|| SELLERS : sold_by
    PRODUCTS }o--|| CATEGORY_TRANSLATION : translated_by
    CUSTOMERS }o--|| GEOLOCATION : located_at
    SELLERS }o--|| GEOLOCATION : located_at
```

---

## Table Descriptions

### 1. `olist_orders_dataset.csv` (99,441 rows)
The core table — one row per order.

| Column | Type | Description |
|--------|------|-------------|
| `order_id` | string (PK) | Unique order identifier |
| `customer_id` | string (FK) | Links to customers table |
| `order_status` | string | Order status: delivered, shipped, canceled, etc. |
| `order_purchase_timestamp` | datetime | Timestamp when the order was placed |
| `order_approved_at` | datetime | Payment approval timestamp |
| `order_delivered_carrier_date` | datetime | When the order was handed to the carrier |
| `order_delivered_customer_date` | datetime | Actual delivery date to customer |
| `order_estimated_delivery_date` | datetime | Estimated delivery date shown to customer |

### 2. `olist_order_items_dataset.csv` (112,650 rows)
One row per item in each order (orders can have multiple items).

| Column | Type | Description |
|--------|------|-------------|
| `order_id` | string (FK) | Links to orders table |
| `order_item_id` | int | Sequential item number within the order |
| `product_id` | string (FK) | Links to products table |
| `seller_id` | string (FK) | Links to sellers table |
| `shipping_limit_date` | datetime | Seller shipping deadline |
| `price` | float | Item price (BRL) |
| `freight_value` | float | Freight/shipping cost (BRL) |

### 3. `olist_customers_dataset.csv` (99,441 rows)
One row per customer (linked to orders).

| Column | Type | Description |
|--------|------|-------------|
| `customer_id` | string (PK) | Unique customer ID (per order) |
| `customer_unique_id` | string | Unique customer across orders (for repeat analysis) |
| `customer_zip_code_prefix` | int | First 5 digits of customer zip code |
| `customer_city` | string | Customer city |
| `customer_state` | string | Customer state (2-letter code) |

### 4. `olist_order_payments_dataset.csv` (103,886 rows)
One row per payment (orders can have multiple payment methods).

| Column | Type | Description |
|--------|------|-------------|
| `order_id` | string (FK) | Links to orders table |
| `payment_sequential` | int | Payment sequence number |
| `payment_type` | string | credit_card, boleto, voucher, debit_card |
| `payment_installments` | int | Number of installments chosen |
| `payment_value` | float | Payment amount (BRL) |

### 5. `olist_order_reviews_dataset.csv` (99,224 rows)
One row per review.

| Column | Type | Description |
|--------|------|-------------|
| `review_id` | string (PK) | Unique review identifier |
| `order_id` | string (FK) | Links to orders table |
| `review_score` | int | Rating from 1 (worst) to 5 (best) |
| `review_comment_title` | string | Review title (often null) |
| `review_comment_message` | string | Review body text (often null) |
| `review_creation_date` | datetime | When the review was submitted |
| `review_answer_timestamp` | datetime | When the review was answered |

### 6. `olist_products_dataset.csv` (32,951 rows)
One row per product.

| Column | Type | Description |
|--------|------|-------------|
| `product_id` | string (PK) | Unique product identifier |
| `product_category_name` | string | Category name in Portuguese |
| `product_name_lenght` | int | Character count of product name |
| `product_description_lenght` | int | Character count of description |
| `product_photos_qty` | int | Number of product photos |
| `product_weight_g` | int | Product weight in grams |
| `product_length_cm` | int | Product length in cm |
| `product_height_cm` | int | Product height in cm |
| `product_width_cm` | int | Product width in cm |

### 7. `olist_sellers_dataset.csv` (3,095 rows)
One row per seller.

| Column | Type | Description |
|--------|------|-------------|
| `seller_id` | string (PK) | Unique seller identifier |
| `seller_zip_code_prefix` | int | First 5 digits of seller zip code |
| `seller_city` | string | Seller city |
| `seller_state` | string | Seller state (2-letter code) |

### 8. `olist_geolocation_dataset.csv` (1,000,163 rows)
Brazilian zip code geolocation data.

| Column | Type | Description |
|--------|------|-------------|
| `geolocation_zip_code_prefix` | int | First 5 digits of zip code |
| `geolocation_lat` | float | Latitude |
| `geolocation_lng` | float | Longitude |
| `geolocation_city` | string | City name |
| `geolocation_state` | string | State (2-letter code) |

### 9. `product_category_name_translation.csv` (71 rows)
Maps Portuguese category names to English.

| Column | Type | Description |
|--------|------|-------------|
| `product_category_name` | string | Category name in Portuguese |
| `product_category_name_english` | string | Category name in English |

---

## Key Business Metrics Derivable

| Metric | Formula / Source |
|--------|-----------------|
| **Revenue** | SUM(price + freight_value) from order_items |
| **AOV** | Revenue / COUNT(DISTINCT order_id) |
| **Basket Size** | COUNT(items) per order |
| **Delivery Days** | delivered_customer_date - purchase_timestamp |
| **Late Delivery Rate** | delivered_customer_date > estimated_delivery_date |
| **Customer Lifetime Value** | SUM(revenue) per customer_unique_id |
| **Repeat Purchase Rate** | Customers with > 1 order / Total customers |
| **NPS Proxy** | (5-star reviews - 1&2-star reviews) / Total reviews |
