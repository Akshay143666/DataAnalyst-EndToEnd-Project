"""
==============================================================================
 03_feature_engineering.py — Customer & Order Feature Engineering
==============================================================================
 Project  : RetailPulse
 Input    : data/processed/retail_pulse_clean.csv
 Output   : data/processed/customer_features.csv
            data/processed/order_features.csv
==============================================================================
"""

import pandas as pd
import numpy as np
import os
import warnings
warnings.filterwarnings('ignore')

PROCESSED = 'data/processed'
print("=" * 60)
print(" RetailPulse - Feature Engineering")
print("=" * 60)

df = pd.read_csv(f'{PROCESSED}/retail_pulse_clean.csv',
                 parse_dates=['order_purchase_timestamp', 'order_delivered_customer_date',
                              'order_estimated_delivery_date'])

delivered = df[df['order_status'] == 'delivered'].copy()

# ============================================================================
# CUSTOMER-LEVEL FEATURES
# ============================================================================
print("\n[1/2] Building customer-level features...")

ref_date = delivered['order_purchase_timestamp'].max() + pd.Timedelta(days=1)

customer_features = delivered.groupby('customer_unique_id').agg(
    total_orders=('order_id', 'nunique'),
    total_items=('order_item_id', 'count'),
    total_spend=('total_item_value', 'sum'),
    avg_order_value=('total_item_value', 'mean'),
    avg_item_price=('price', 'mean'),
    total_freight=('freight_value', 'sum'),
    avg_freight=('freight_value', 'mean'),
    first_order_date=('order_purchase_timestamp', 'min'),
    last_order_date=('order_purchase_timestamp', 'max'),
    avg_review_score=('review_score', 'mean'),
    avg_delivery_days=('delivery_days', 'mean'),
    late_deliveries=('is_late_delivery', 'sum'),
    total_installments=('payment_installments_max', 'max'),
    n_unique_categories=('product_category_english', 'nunique'),
    primary_state=('customer_state', 'first'),
    primary_city=('customer_city', 'first'),
    weekend_orders=('is_weekend', 'sum'),
).reset_index()

# Derived features
customer_features['recency_days'] = (ref_date - customer_features['last_order_date']).dt.days
customer_features['customer_lifetime_days'] = (
    customer_features['last_order_date'] - customer_features['first_order_date']
).dt.days
customer_features['avg_items_per_order'] = (
    customer_features['total_items'] / customer_features['total_orders']
)
customer_features['freight_ratio'] = (
    customer_features['total_freight'] / customer_features['total_spend']
).clip(0, 1)
customer_features['is_repeat_customer'] = (customer_features['total_orders'] > 1).astype(int)
customer_features['weekend_order_ratio'] = (
    customer_features['weekend_orders'] / customer_features['total_orders']
)
customer_features['late_delivery_ratio'] = (
    customer_features['late_deliveries'] / customer_features['total_orders']
)

# Drop intermediate date columns
customer_features.drop(columns=['first_order_date', 'last_order_date'], inplace=True)

print(f"  Customer features shape: {customer_features.shape}")
print(f"  Repeat customers: {customer_features['is_repeat_customer'].sum():,} "
      f"({customer_features['is_repeat_customer'].mean()*100:.1f}%)")

# ============================================================================
# ORDER-LEVEL FEATURES
# ============================================================================
print("\n[2/2] Building order-level features...")

order_features = delivered.groupby('order_id').agg(
    customer_unique_id=('customer_unique_id', 'first'),
    order_date=('order_purchase_timestamp', 'first'),
    order_year_month=('order_year_month', 'first'),
    items_count=('order_item_id', 'count'),
    total_value=('total_item_value', 'sum'),
    total_price=('price', 'sum'),
    total_freight=('freight_value', 'sum'),
    n_unique_products=('product_id', 'nunique'),
    n_unique_sellers=('seller_id', 'nunique'),
    n_unique_categories=('product_category_english', 'nunique'),
    avg_review_score=('review_score', 'mean'),
    delivery_days=('delivery_days', 'first'),
    is_late=('is_late_delivery', 'max'),
    payment_value=('total_payment_value', 'first'),
    payment_type=('payment_type_primary', 'first'),
    installments=('payment_installments_max', 'first'),
    customer_state=('customer_state', 'first'),
    is_weekend=('is_weekend', 'first'),
    order_hour=('order_hour', 'first'),
).reset_index()

order_features['is_multi_item'] = (order_features['items_count'] > 1).astype(int)
order_features['is_multi_seller'] = (order_features['n_unique_sellers'] > 1).astype(int)
order_features['freight_ratio'] = (order_features['total_freight'] / order_features['total_value']).clip(0, 1)
order_features['price_per_item'] = order_features['total_price'] / order_features['items_count']

print(f"  Order features shape: {order_features.shape}")
print(f"  Multi-item orders: {order_features['is_multi_item'].sum():,} "
      f"({order_features['is_multi_item'].mean()*100:.1f}%)")

# ============================================================================
# SAVE
# ============================================================================
customer_features.to_csv(f'{PROCESSED}/customer_features.csv', index=False)
order_features.to_csv(f'{PROCESSED}/order_features.csv', index=False)

print(f"\nSaved: customer_features.csv ({customer_features.shape})")
print(f"Saved: order_features.csv ({order_features.shape})")
print("=" * 60)
