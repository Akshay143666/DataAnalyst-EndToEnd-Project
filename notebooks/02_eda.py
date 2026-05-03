"""
==============================================================================
 02_eda.py — Exploratory Data Analysis
==============================================================================
 Project  : RetailPulse — E-Commerce Sales & Customer Intelligence Platform
 Author   : Akshay Gupta
 Input    : data/processed/retail_pulse_clean.csv
 Output   : assets/eda_*.png (visualization exports)
==============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import os
import warnings

warnings.filterwarnings('ignore')

# ── Style Configuration ──────────────────────────────────────────────────────
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")
COLORS = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B',
          '#44BBA4', '#E94F37', '#393E41', '#8E9AAF', '#6C5B7B']
FIG_DIR = 'assets'
os.makedirs(FIG_DIR, exist_ok=True)

def save_fig(name):
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, f'eda_{name}.png'), dpi=150, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"  Saved: eda_{name}.png")

# ── Load Data ─────────────────────────────────────────────────────────────────
print("=" * 60)
print(" RetailPulse - Exploratory Data Analysis")
print("=" * 60)

df = pd.read_csv('data/processed/retail_pulse_clean.csv', parse_dates=[
    'order_purchase_timestamp', 'order_approved_at',
    'order_delivered_carrier_date', 'order_delivered_customer_date',
    'order_estimated_delivery_date'
])

# Filter to delivered orders for most analyses
delivered = df[df['order_status'] == 'delivered'].copy()
print(f"Total records: {len(df):,} | Delivered: {len(delivered):,}")

# ============================================================================
# 1. REVENUE OVERVIEW
# ============================================================================
print("\n[1/8] Revenue Overview...")

monthly_rev = (delivered.groupby('order_year_month')
               .agg(revenue=('total_item_value', 'sum'),
                    orders=('order_id', 'nunique'),
                    avg_order_value=('total_item_value', 'mean'))
               .reset_index()
               .sort_values('order_year_month'))

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('Revenue & Order Overview', fontsize=16, fontweight='bold', y=1.02)

# 1a: Monthly Revenue Trend
ax = axes[0, 0]
ax.fill_between(range(len(monthly_rev)), monthly_rev['revenue'], alpha=0.3, color=COLORS[0])
ax.plot(range(len(monthly_rev)), monthly_rev['revenue'], color=COLORS[0], linewidth=2, marker='o', markersize=4)
ax.set_title('Monthly Revenue Trend (R$)', fontweight='bold')
ax.set_xticks(range(0, len(monthly_rev), 3))
ax.set_xticklabels(monthly_rev['order_year_month'].iloc[::3], rotation=45, ha='right', fontsize=8)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x/1000:.0f}K'))
ax.set_xlabel('Month')
ax.set_ylabel('Revenue')

# 1b: Monthly Order Count
ax = axes[0, 1]
ax.bar(range(len(monthly_rev)), monthly_rev['orders'], color=COLORS[1], alpha=0.8)
ax.set_title('Monthly Order Volume', fontweight='bold')
ax.set_xticks(range(0, len(monthly_rev), 3))
ax.set_xticklabels(monthly_rev['order_year_month'].iloc[::3], rotation=45, ha='right', fontsize=8)
ax.set_xlabel('Month')
ax.set_ylabel('Orders')

# 1c: AOV Trend
ax = axes[1, 0]
ax.plot(range(len(monthly_rev)), monthly_rev['avg_order_value'], color=COLORS[2],
        linewidth=2, marker='s', markersize=4)
ax.axhline(y=monthly_rev['avg_order_value'].mean(), color='gray', linestyle='--', alpha=0.7,
           label=f"Avg: R${monthly_rev['avg_order_value'].mean():.2f}")
ax.set_title('Average Order Value (AOV) Trend', fontweight='bold')
ax.set_xticks(range(0, len(monthly_rev), 3))
ax.set_xticklabels(monthly_rev['order_year_month'].iloc[::3], rotation=45, ha='right', fontsize=8)
ax.legend()
ax.set_xlabel('Month')
ax.set_ylabel('AOV (R$)')

# 1d: Revenue MoM Growth %
monthly_rev['mom_growth'] = monthly_rev['revenue'].pct_change() * 100
ax = axes[1, 1]
colors_growth = [COLORS[0] if v >= 0 else COLORS[3] for v in monthly_rev['mom_growth'].fillna(0)]
ax.bar(range(len(monthly_rev)), monthly_rev['mom_growth'].fillna(0), color=colors_growth, alpha=0.8)
ax.axhline(y=0, color='black', linewidth=0.8)
ax.set_title('Revenue Month-over-Month Growth %', fontweight='bold')
ax.set_xticks(range(0, len(monthly_rev), 3))
ax.set_xticklabels(monthly_rev['order_year_month'].iloc[::3], rotation=45, ha='right', fontsize=8)
ax.set_xlabel('Month')
ax.set_ylabel('MoM Growth %')

save_fig('01_revenue_overview')

# ============================================================================
# 2. PRODUCT & CATEGORY ANALYSIS
# ============================================================================
print("[2/8] Product & Category Analysis...")

cat_rev = (delivered.groupby('product_category_english')
           .agg(revenue=('total_item_value', 'sum'),
                orders=('order_id', 'nunique'),
                avg_price=('price', 'mean'))
           .sort_values('revenue', ascending=False)
           .head(15)
           .reset_index())

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.suptitle('Product Category Performance', fontsize=16, fontweight='bold', y=1.02)

# Top 15 categories by revenue
ax = axes[0]
bars = ax.barh(range(len(cat_rev)), cat_rev['revenue'], color=COLORS[0], alpha=0.85)
ax.set_yticks(range(len(cat_rev)))
ax.set_yticklabels(cat_rev['product_category_english'], fontsize=9)
ax.invert_yaxis()
ax.set_title('Top 15 Categories by Revenue', fontweight='bold')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x/1000:.0f}K'))
for bar, val in zip(bars, cat_rev['revenue']):
    ax.text(bar.get_width() + 5000, bar.get_y() + bar.get_height()/2,
            f'R${val/1000:.0f}K', va='center', fontsize=8)

# Average price by top categories
ax = axes[1]
ax.barh(range(len(cat_rev)), cat_rev['avg_price'], color=COLORS[1], alpha=0.85)
ax.set_yticks(range(len(cat_rev)))
ax.set_yticklabels(cat_rev['product_category_english'], fontsize=9)
ax.invert_yaxis()
ax.set_title('Avg Price by Top 15 Categories', fontweight='bold')
ax.set_xlabel('Average Price (R$)')

save_fig('02_category_performance')

# ============================================================================
# 3. CUSTOMER GEOGRAPHIC DISTRIBUTION
# ============================================================================
print("[3/8] Customer Geographic Analysis...")

state_stats = (delivered.groupby('customer_state')
               .agg(orders=('order_id', 'nunique'),
                    revenue=('total_item_value', 'sum'),
                    customers=('customer_unique_id', 'nunique'))
               .sort_values('revenue', ascending=False)
               .reset_index())

fig, axes = plt.subplots(1, 2, figsize=(16, 7))
fig.suptitle('Customer Geographic Distribution', fontsize=16, fontweight='bold', y=1.02)

# Top 10 states by revenue
top_states = state_stats.head(10)
ax = axes[0]
ax.barh(range(len(top_states)), top_states['revenue'], color=COLORS[5], alpha=0.85)
ax.set_yticks(range(len(top_states)))
ax.set_yticklabels(top_states['customer_state'], fontsize=11, fontweight='bold')
ax.invert_yaxis()
ax.set_title('Top 10 States by Revenue', fontweight='bold')
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x/1e6:.1f}M'))

# Revenue concentration pie
ax = axes[1]
top5 = state_stats.head(5)
others = pd.DataFrame({'customer_state': ['Others'], 'revenue': [state_stats.iloc[5:]['revenue'].sum()]})
pie_data = pd.concat([top5[['customer_state', 'revenue']], others])
ax.pie(pie_data['revenue'], labels=pie_data['customer_state'], autopct='%1.1f%%',
       colors=COLORS[:6], startangle=90, textprops={'fontsize': 10})
ax.set_title('Revenue Concentration by State', fontweight='bold')

save_fig('03_geographic_distribution')

# ============================================================================
# 4. PAYMENT ANALYSIS
# ============================================================================
print("[4/8] Payment Analysis...")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Payment Behavior Analysis', fontsize=16, fontweight='bold', y=1.02)

# Payment method distribution
payment_dist = delivered.groupby('payment_type_primary')['order_id'].nunique().sort_values(ascending=False)
ax = axes[0]
wedges, texts, autotexts = ax.pie(payment_dist.values, labels=payment_dist.index,
                                   autopct='%1.1f%%', colors=COLORS[:len(payment_dist)],
                                   startangle=90, textprops={'fontsize': 10})
ax.set_title('Payment Method Distribution', fontweight='bold')

# Installment distribution
ax = axes[1]
installments = delivered[delivered['payment_installments_max'] <= 12]['payment_installments_max']
ax.hist(installments, bins=range(1, 14), color=COLORS[0], alpha=0.8, edgecolor='white', rwidth=0.85)
ax.set_title('Installment Distribution', fontweight='bold')
ax.set_xlabel('Number of Installments')
ax.set_ylabel('Order Count')
ax.set_xticks(range(1, 13))

# Avg payment by method
avg_pay = delivered.groupby('payment_type_primary')['total_payment_value'].mean().sort_values(ascending=False)
ax = axes[2]
ax.bar(avg_pay.index, avg_pay.values, color=COLORS[1], alpha=0.85)
ax.set_title('Avg Payment Value by Method', fontweight='bold')
ax.set_ylabel('Avg Payment (R$)')
ax.tick_params(axis='x', rotation=20)

save_fig('04_payment_analysis')

# ============================================================================
# 5. DELIVERY PERFORMANCE
# ============================================================================
print("[5/8] Delivery Performance...")

del_data = delivered.dropna(subset=['delivery_days'])

fig, axes = plt.subplots(2, 2, figsize=(16, 10))
fig.suptitle('Delivery Performance Analysis', fontsize=16, fontweight='bold', y=1.02)

# Delivery time distribution
ax = axes[0, 0]
ax.hist(del_data['delivery_days'].clip(0, 60), bins=50, color=COLORS[0], alpha=0.8, edgecolor='white')
ax.axvline(del_data['delivery_days'].median(), color=COLORS[3], linestyle='--',
           label=f"Median: {del_data['delivery_days'].median():.0f} days")
ax.set_title('Delivery Time Distribution', fontweight='bold')
ax.set_xlabel('Delivery Days')
ax.set_ylabel('Count')
ax.legend()

# Late delivery rate by state
late_by_state = (del_data.groupby('customer_state')['is_late_delivery']
                 .mean().sort_values(ascending=False).head(10) * 100)
ax = axes[0, 1]
ax.barh(range(len(late_by_state)), late_by_state.values, color=COLORS[3], alpha=0.8)
ax.set_yticks(range(len(late_by_state)))
ax.set_yticklabels(late_by_state.index)
ax.invert_yaxis()
ax.set_title('Late Delivery Rate by State (Top 10)', fontweight='bold')
ax.set_xlabel('Late Delivery %')

# Delivery time vs review score
ax = axes[1, 0]
review_del = del_data.dropna(subset=['review_score'])
avg_del_by_score = review_del.groupby('review_score')['delivery_days'].median()
ax.bar(avg_del_by_score.index, avg_del_by_score.values, color=COLORS[5], alpha=0.85)
ax.set_title('Median Delivery Days by Review Score', fontweight='bold')
ax.set_xlabel('Review Score')
ax.set_ylabel('Median Delivery Days')
ax.set_xticks([1, 2, 3, 4, 5])

# Monthly late delivery trend
monthly_late = (del_data.groupby('order_year_month')['is_late_delivery']
                .mean().reset_index().sort_values('order_year_month'))
ax = axes[1, 1]
ax.plot(range(len(monthly_late)), monthly_late['is_late_delivery'] * 100,
        color=COLORS[3], linewidth=2, marker='o', markersize=4)
ax.set_title('Late Delivery Rate Trend (%)', fontweight='bold')
ax.set_xticks(range(0, len(monthly_late), 3))
ax.set_xticklabels(monthly_late['order_year_month'].iloc[::3], rotation=45, ha='right', fontsize=8)
ax.set_ylabel('Late Delivery %')
ax.set_xlabel('Month')

save_fig('05_delivery_performance')

# ============================================================================
# 6. REVIEW SCORE ANALYSIS
# ============================================================================
print("[6/8] Review Score Analysis...")

review_data = delivered.dropna(subset=['review_score'])

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Customer Satisfaction Analysis', fontsize=16, fontweight='bold', y=1.02)

# Review score distribution
ax = axes[0]
score_dist = review_data['review_score'].value_counts().sort_index()
bar_colors = [COLORS[3], COLORS[3], COLORS[2], COLORS[0], COLORS[0]]
ax.bar(score_dist.index, score_dist.values, color=bar_colors, alpha=0.85, edgecolor='white')
ax.set_title('Review Score Distribution', fontweight='bold')
ax.set_xlabel('Score')
ax.set_ylabel('Count')
ax.set_xticks([1, 2, 3, 4, 5])
for i, v in enumerate(score_dist.values):
    ax.text(score_dist.index[i], v + 200, f'{v/len(review_data)*100:.1f}%', ha='center', fontsize=9)

# Monthly avg review score
monthly_review = (review_data.groupby('order_year_month')['review_score']
                  .mean().reset_index().sort_values('order_year_month'))
ax = axes[1]
ax.plot(range(len(monthly_review)), monthly_review['review_score'],
        color=COLORS[0], linewidth=2, marker='o', markersize=4)
ax.axhline(y=review_data['review_score'].mean(), color='gray', linestyle='--',
           alpha=0.7, label=f"Overall: {review_data['review_score'].mean():.2f}")
ax.set_title('Monthly Avg Review Score', fontweight='bold')
ax.set_xticks(range(0, len(monthly_review), 3))
ax.set_xticklabels(monthly_review['order_year_month'].iloc[::3], rotation=45, ha='right', fontsize=8)
ax.legend()
ax.set_ylim(3, 5)

# Review score by top categories
top_cats = cat_rev['product_category_english'].head(8)
cat_reviews = review_data[review_data['product_category_english'].isin(top_cats)]
ax = axes[2]
cat_scores = cat_reviews.groupby('product_category_english')['review_score'].mean().sort_values()
ax.barh(range(len(cat_scores)), cat_scores.values, color=COLORS[5], alpha=0.85)
ax.set_yticks(range(len(cat_scores)))
ax.set_yticklabels(cat_scores.index, fontsize=9)
ax.set_title('Avg Review Score by Category', fontweight='bold')
ax.set_xlabel('Avg Review Score')
ax.set_xlim(3, 5)

save_fig('06_review_analysis')

# ============================================================================
# 7. TIME PATTERNS
# ============================================================================
print("[7/8] Time Patterns...")

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
fig.suptitle('Order Time Patterns', fontsize=16, fontweight='bold', y=1.02)

# Orders by day of week
day_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
dow_counts = delivered['order_day_of_week'].value_counts().reindex(day_order)
ax = axes[0]
bars = ax.bar(range(7), dow_counts.values, color=COLORS[0], alpha=0.85)
bars[5].set_color(COLORS[2])
bars[6].set_color(COLORS[2])
ax.set_xticks(range(7))
ax.set_xticklabels(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'])
ax.set_title('Orders by Day of Week', fontweight='bold')
ax.set_ylabel('Order Count')

# Orders by hour
hourly = delivered.groupby('order_hour')['order_id'].nunique()
ax = axes[1]
ax.fill_between(hourly.index, hourly.values, alpha=0.3, color=COLORS[1])
ax.plot(hourly.index, hourly.values, color=COLORS[1], linewidth=2)
ax.set_title('Orders by Hour of Day', fontweight='bold')
ax.set_xlabel('Hour')
ax.set_ylabel('Order Count')
ax.set_xticks(range(0, 24, 3))

# Heatmap: Day of Week x Hour
pivot_heat = delivered.groupby(['order_day_of_week', 'order_hour'])['order_id'].nunique().unstack(fill_value=0)
pivot_heat = pivot_heat.reindex(day_order)
ax = axes[2]
sns.heatmap(pivot_heat, cmap='YlOrRd', ax=ax, cbar_kws={'label': 'Orders'})
ax.set_title('Orders Heatmap: Day x Hour', fontweight='bold')
ax.set_xlabel('Hour')
ax.set_ylabel('')

save_fig('07_time_patterns')

# ============================================================================
# 8. CORRELATION ANALYSIS
# ============================================================================
print("[8/8] Correlation Analysis...")

corr_cols = ['price', 'freight_value', 'product_weight_g', 'product_photos_qty',
             'payment_installments_max', 'review_score', 'delivery_days']
corr_matrix = delivered[corr_cols].corr()

fig, ax = plt.subplots(figsize=(10, 8))
mask = np.triu(np.ones_like(corr_matrix, dtype=bool))
sns.heatmap(corr_matrix, mask=mask, annot=True, fmt='.2f', cmap='RdBu_r',
            center=0, square=True, linewidths=1, ax=ax,
            cbar_kws={'label': 'Correlation'})
ax.set_title('Feature Correlation Matrix', fontsize=14, fontweight='bold')

save_fig('08_correlation_matrix')

# ── Summary Statistics ────────────────────────────────────────────────────────
print("\n" + "=" * 60)
print(" EDA Key Findings Summary")
print("=" * 60)
print(f"  Total Revenue: R$ {delivered['total_item_value'].sum():,.2f}")
print(f"  Total Orders: {delivered['order_id'].nunique():,}")
print(f"  Unique Customers: {delivered['customer_unique_id'].nunique():,}")
print(f"  Average Order Value: R$ {delivered.groupby('order_id')['total_item_value'].sum().mean():.2f}")
print(f"  Median Delivery Time: {del_data['delivery_days'].median():.0f} days")
print(f"  Late Delivery Rate: {del_data['is_late_delivery'].mean()*100:.1f}%")
print(f"  Avg Review Score: {review_data['review_score'].mean():.2f}")
print(f"  Top State: {state_stats.iloc[0]['customer_state']} "
      f"(R$ {state_stats.iloc[0]['revenue']:,.0f})")
print(f"  Top Category: {cat_rev.iloc[0]['product_category_english']} "
      f"(R$ {cat_rev.iloc[0]['revenue']:,.0f})")
print(f"\n  All 8 visualizations saved to: {FIG_DIR}/")
print("=" * 60)
