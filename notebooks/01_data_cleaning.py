"""
==============================================================================
 01_data_cleaning.py — Data Cleaning & Preprocessing Pipeline
==============================================================================
 Project  : RetailPulse — E-Commerce Sales & Customer Intelligence Platform
 Author   : Akshay Gupta
 Purpose  : Load, clean, merge, and transform the Olist e-commerce dataset
            into analysis-ready format.
 Input    : data/raw/*.csv (9 raw CSV files from Kaggle)
 Output   : data/processed/retail_pulse_clean.csv
            data/processed/data_quality_report.txt
==============================================================================
"""

# ============================================================================
# 1. IMPORTS & CONFIGURATION
# ============================================================================
import pandas as pd
import numpy as np
import os
import warnings
from datetime import datetime

warnings.filterwarnings('ignore')
pd.set_option('display.max_columns', None)
pd.set_option('display.width', 120)

# Paths
RAW_DIR = os.path.join('data', 'raw')
PROCESSED_DIR = os.path.join('data', 'processed')
os.makedirs(PROCESSED_DIR, exist_ok=True)

print("=" * 70)
print(" RetailPulse — Data Cleaning Pipeline")
print("=" * 70)
print(f" Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
print("=" * 70)

# ============================================================================
# 2. LOAD RAW DATA
# ============================================================================
print("\n📂 Loading raw datasets...")

orders = pd.read_csv(os.path.join(RAW_DIR, 'olist_orders_dataset.csv'))
order_items = pd.read_csv(os.path.join(RAW_DIR, 'olist_order_items_dataset.csv'))
customers = pd.read_csv(os.path.join(RAW_DIR, 'olist_customers_dataset.csv'))
payments = pd.read_csv(os.path.join(RAW_DIR, 'olist_order_payments_dataset.csv'))
reviews = pd.read_csv(os.path.join(RAW_DIR, 'olist_order_reviews_dataset.csv'))
products = pd.read_csv(os.path.join(RAW_DIR, 'olist_products_dataset.csv'))
sellers = pd.read_csv(os.path.join(RAW_DIR, 'olist_sellers_dataset.csv'))
geolocation = pd.read_csv(os.path.join(RAW_DIR, 'olist_geolocation_dataset.csv'))
category_trans = pd.read_csv(os.path.join(RAW_DIR, 'product_category_name_translation.csv'))

datasets = {
    'orders': orders, 'order_items': order_items, 'customers': customers,
    'payments': payments, 'reviews': reviews, 'products': products,
    'sellers': sellers, 'geolocation': geolocation, 'category_translation': category_trans
}

for name, df in datasets.items():
    print(f"  ✅ {name:25s} → {df.shape[0]:>10,} rows × {df.shape[1]:>3} columns")

# ============================================================================
# 3. INITIAL DATA QUALITY ASSESSMENT
# ============================================================================
print("\n🔍 Initial Data Quality Assessment")
print("-" * 70)

quality_report = []

for name, df in datasets.items():
    total = df.shape[0] * df.shape[1]
    missing = df.isnull().sum().sum()
    duplicates = df.duplicated().sum()
    quality_report.append({
        'Table': name,
        'Rows': df.shape[0],
        'Columns': df.shape[1],
        'Missing Values': missing,
        'Missing %': round(missing / total * 100, 2),
        'Duplicates': duplicates
    })

quality_df = pd.DataFrame(quality_report)
print(quality_df.to_string(index=False))

# ============================================================================
# 4. DATA TYPE CONVERSIONS
# ============================================================================
print("\n🔧 Converting data types...")

# Convert datetime columns in orders
datetime_cols = [
    'order_purchase_timestamp', 'order_approved_at',
    'order_delivered_carrier_date', 'order_delivered_customer_date',
    'order_estimated_delivery_date'
]
for col in datetime_cols:
    orders[col] = pd.to_datetime(orders[col], errors='coerce')
print("  ✅ Orders: 5 datetime columns converted")

# Convert datetime in order_items
order_items['shipping_limit_date'] = pd.to_datetime(
    order_items['shipping_limit_date'], errors='coerce'
)
print("  ✅ Order Items: shipping_limit_date converted")

# Convert datetime in reviews
reviews['review_creation_date'] = pd.to_datetime(
    reviews['review_creation_date'], errors='coerce'
)
reviews['review_answer_timestamp'] = pd.to_datetime(
    reviews['review_answer_timestamp'], errors='coerce'
)
print("  ✅ Reviews: 2 datetime columns converted")

# ============================================================================
# 5. TRANSLATE PRODUCT CATEGORIES TO ENGLISH
# ============================================================================
print("\n🌐 Translating product categories to English...")

products = products.merge(category_trans, on='product_category_name', how='left')
products['product_category_english'] = products['product_category_name_english'].fillna('other')
products.drop(columns=['product_category_name_english'], inplace=True)

n_translated = products['product_category_english'].ne('other').sum()
print(f"  ✅ {n_translated:,} products translated, "
      f"{products['product_category_english'].eq('other').sum()} defaulted to 'other'")

# ============================================================================
# 6. HANDLE MISSING VALUES
# ============================================================================
print("\n🩹 Handling missing values...")

# Orders: Missing delivery dates (orders not yet delivered)
print(f"  Orders - missing approved_at: {orders['order_approved_at'].isnull().sum()}")
print(f"  Orders - missing delivered_carrier: {orders['order_delivered_carrier_date'].isnull().sum()}")
print(f"  Orders - missing delivered_customer: {orders['order_delivered_customer_date'].isnull().sum()}")

# Products: Fill missing dimensions with median
product_numeric_cols = ['product_weight_g', 'product_length_cm', 'product_height_cm', 'product_width_cm',
                        'product_name_lenght', 'product_description_lenght', 'product_photos_qty']
for col in product_numeric_cols:
    median_val = products[col].median()
    missing_count = products[col].isnull().sum()
    if missing_count > 0:
        products[col].fillna(median_val, inplace=True)
        print(f"  Products - {col}: {missing_count} nulls filled with median ({median_val})")

# Products: Fill missing category
products['product_category_name'].fillna('unknown', inplace=True)

# Reviews: Missing comment title and message (expected — not all reviews have text)
reviews['review_comment_title'] = reviews['review_comment_title'].fillna('')
reviews['review_comment_message'] = reviews['review_comment_message'].fillna('')
print(f"  Reviews - filled empty comment titles and messages with empty string")

# ============================================================================
# 7. MERGE INTO UNIFIED DATASET
# ============================================================================
print("\n🔗 Merging tables into unified dataset...")

# Step 1: Orders + Customers
df = orders.merge(customers, on='customer_id', how='left')
print(f"  Step 1: Orders + Customers → {df.shape[0]:,} rows")

# Step 2: + Order Items (this creates multiple rows per order if multi-item)
df = df.merge(order_items, on='order_id', how='left')
print(f"  Step 2: + Order Items → {df.shape[0]:,} rows")

# Step 3: + Products
df = df.merge(
    products[['product_id', 'product_category_name', 'product_category_english',
              'product_weight_g', 'product_length_cm', 'product_height_cm',
              'product_width_cm', 'product_photos_qty']],
    on='product_id', how='left'
)
print(f"  Step 3: + Products → {df.shape[0]:,} rows")

# Step 4: + Sellers
df = df.merge(
    sellers.rename(columns={'seller_city': 'seller_city', 'seller_state': 'seller_state'}),
    on='seller_id', how='left'
)
print(f"  Step 4: + Sellers → {df.shape[0]:,} rows")

# Step 5: + Payments (aggregate to order level first to avoid further row multiplication)
payment_agg = payments.groupby('order_id').agg(
    total_payment_value=('payment_value', 'sum'),
    payment_installments_max=('payment_installments', 'max'),
    payment_type_primary=('payment_type', 'first'),
    n_payment_methods=('payment_type', 'nunique')
).reset_index()
df = df.merge(payment_agg, on='order_id', how='left')
print(f"  Step 5: + Payments (aggregated) → {df.shape[0]:,} rows")

# Step 6: + Reviews (one review per order)
review_cols = ['order_id', 'review_score', 'review_comment_title', 'review_comment_message']
df = df.merge(reviews[review_cols], on='order_id', how='left')
print(f"  Step 6: + Reviews → {df.shape[0]:,} rows")

# ============================================================================
# 8. FEATURE ENGINEERING — DATE FEATURES
# ============================================================================
print("\n⚙️  Engineering date features...")

# Delivery duration (days)
df['delivery_days'] = (
    df['order_delivered_customer_date'] - df['order_purchase_timestamp']
).dt.total_seconds() / 86400
df['delivery_days'] = df['delivery_days'].round(1)

# Estimated vs actual delivery (negative = early, positive = late)
df['delivery_diff_days'] = (
    df['order_delivered_customer_date'] - df['order_estimated_delivery_date']
).dt.total_seconds() / 86400
df['delivery_diff_days'] = df['delivery_diff_days'].round(1)

# Is late delivery?
df['is_late_delivery'] = (df['delivery_diff_days'] > 0).astype(int)

# Order date components
df['order_year'] = df['order_purchase_timestamp'].dt.year
df['order_month'] = df['order_purchase_timestamp'].dt.month
df['order_year_month'] = df['order_purchase_timestamp'].dt.to_period('M').astype(str)
df['order_day_of_week'] = df['order_purchase_timestamp'].dt.day_name()
df['order_hour'] = df['order_purchase_timestamp'].dt.hour
df['is_weekend'] = df['order_purchase_timestamp'].dt.dayofweek.isin([5, 6]).astype(int)

# Hour bucket
df['order_hour_bucket'] = pd.cut(
    df['order_hour'],
    bins=[-1, 6, 12, 18, 24],
    labels=['Night (0-6)', 'Morning (7-12)', 'Afternoon (13-18)', 'Evening (19-24)']
)

# Total item value (price + freight)
df['total_item_value'] = df['price'] + df['freight_value']

# Freight ratio
df['freight_ratio'] = np.where(
    df['total_item_value'] > 0,
    df['freight_value'] / df['total_item_value'],
    0
)

print(f"  ✅ Created: delivery_days, delivery_diff_days, is_late_delivery")
print(f"  ✅ Created: order_year, order_month, order_year_month, order_day_of_week")
print(f"  ✅ Created: order_hour, is_weekend, order_hour_bucket")
print(f"  ✅ Created: total_item_value, freight_ratio")

# ============================================================================
# 9. REMOVE OUTLIERS (IQR Method on price)
# ============================================================================
print("\n📊 Handling outliers...")

before_count = len(df)

# Remove extreme price outliers (> 3 * IQR above Q3)
Q1 = df['price'].quantile(0.25)
Q3 = df['price'].quantile(0.75)
IQR = Q3 - Q1
upper_bound = Q3 + 3 * IQR  # Using 3x IQR (generous) to keep most data

outlier_mask = df['price'] > upper_bound
outlier_count = outlier_mask.sum()
print(f"  Price IQR: Q1={Q1:.2f}, Q3={Q3:.2f}, IQR={IQR:.2f}")
print(f"  Upper bound (Q3 + 3*IQR): {upper_bound:.2f}")
print(f"  Outliers found: {outlier_count:,} ({outlier_count/before_count*100:.2f}%)")
print(f"  ℹ️  Keeping outliers but flagging them (is_price_outlier column)")

df['is_price_outlier'] = outlier_mask.astype(int)

# ============================================================================
# 10. FILTER TO DELIVERED ORDERS ONLY (for main analysis)
# ============================================================================
print("\n📋 Order status distribution:")
status_counts = df.groupby('order_status')['order_id'].nunique()
for status, count in status_counts.items():
    marker = " ← primary" if status == 'delivered' else ""
    print(f"  {status:20s}: {count:>6,} orders{marker}")

# Keep all orders but flag delivered ones
df['is_delivered'] = (df['order_status'] == 'delivered').astype(int)
delivered_pct = df['is_delivered'].mean() * 100
print(f"\n  ✅ Delivered orders: {delivered_pct:.1f}% of total (keeping all, flagged)")

# ============================================================================
# 11. STANDARDIZE TEXT FIELDS
# ============================================================================
print("\n📝 Standardizing text fields...")

df['customer_city'] = df['customer_city'].str.strip().str.lower().str.title()
df['seller_city'] = df['seller_city'].str.strip().str.lower().str.title()
df['product_category_english'] = df['product_category_english'].str.strip().str.lower().str.replace('_', ' ').str.title()

print("  ✅ Standardized: customer_city, seller_city, product_category_english")

# ============================================================================
# 12. FINAL DATASET SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print(" FINAL CLEANED DATASET SUMMARY")
print("=" * 70)
print(f"  Total rows:    {df.shape[0]:>10,}")
print(f"  Total columns: {df.shape[1]:>10}")
print(f"  Unique orders: {df['order_id'].nunique():>10,}")
print(f"  Unique customers: {df['customer_unique_id'].nunique():>10,}")
print(f"  Date range:    {df['order_purchase_timestamp'].min().strftime('%Y-%m-%d')} to "
      f"{df['order_purchase_timestamp'].max().strftime('%Y-%m-%d')}")
print(f"  Total revenue: R$ {df['total_item_value'].sum():>12,.2f}")
print(f"  Avg order value: R$ {df.groupby('order_id')['total_item_value'].sum().mean():>8,.2f}")

# Missing values in final dataset
missing_final = df.isnull().sum()
missing_final = missing_final[missing_final > 0]
if len(missing_final) > 0:
    print(f"\n  Remaining missing values (expected for undelivered orders):")
    for col, count in missing_final.items():
        print(f"    {col}: {count:,} ({count/len(df)*100:.1f}%)")

# Column list
print(f"\n  Columns ({df.shape[1]}):")
for i, col in enumerate(df.columns, 1):
    dtype = str(df[col].dtype)[:10]
    print(f"    {i:2d}. {col:40s} [{dtype}]")

# ============================================================================
# 13. SAVE CLEANED DATA
# ============================================================================
output_path = os.path.join(PROCESSED_DIR, 'retail_pulse_clean.csv')
df.to_csv(output_path, index=False)
print(f"\n💾 Cleaned dataset saved to: {output_path}")
print(f"   File size: {os.path.getsize(output_path) / (1024*1024):.1f} MB")

# Save data quality report
report_path = os.path.join(PROCESSED_DIR, 'data_quality_report.txt')
with open(report_path, 'w') as f:
    f.write("RetailPulse — Data Quality Report\n")
    f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    f.write("=" * 70 + "\n\n")
    f.write(f"Final Dataset Shape: {df.shape}\n")
    f.write(f"Unique Orders: {df['order_id'].nunique()}\n")
    f.write(f"Unique Customers: {df['customer_unique_id'].nunique()}\n")
    f.write(f"Date Range: {df['order_purchase_timestamp'].min()} to {df['order_purchase_timestamp'].max()}\n")
    f.write(f"Total Revenue: R$ {df['total_item_value'].sum():,.2f}\n\n")
    f.write("Missing Values:\n")
    f.write(df.isnull().sum().to_string())
    f.write("\n\nData Types:\n")
    f.write(df.dtypes.to_string())

print(f"📋 Quality report saved to: {report_path}")
print(f"\n✅ Data cleaning complete!")
print("=" * 70)
