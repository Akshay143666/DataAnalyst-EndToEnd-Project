"""
==============================================================================
 04_rfm_segmentation.py — RFM Customer Segmentation
==============================================================================
 Project  : RetailPulse
 Input    : data/processed/retail_pulse_clean.csv
 Output   : data/processed/rfm_segments.csv, assets/eda_09_rfm_*.png
==============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import os
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-whitegrid')
COLORS = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D', '#3B1F2B',
          '#44BBA4', '#E94F37', '#393E41', '#8E9AAF', '#6C5B7B']

print("=" * 60)
print(" RetailPulse - RFM Customer Segmentation")
print("=" * 60)

df = pd.read_csv('data/processed/retail_pulse_clean.csv',
                 parse_dates=['order_purchase_timestamp'])
delivered = df[df['order_status'] == 'delivered'].copy()

# ============================================================================
# 1. CALCULATE RFM METRICS
# ============================================================================
print("\n[1/4] Calculating RFM metrics...")

ref_date = delivered['order_purchase_timestamp'].max() + pd.Timedelta(days=1)

rfm = delivered.groupby('customer_unique_id').agg(
    recency=('order_purchase_timestamp', lambda x: (ref_date - x.max()).days),
    frequency=('order_id', 'nunique'),
    monetary=('total_item_value', 'sum')
).reset_index()

print(f"  Customers analyzed: {len(rfm):,}")
print(f"  Recency  - Mean: {rfm['recency'].mean():.0f} days, Median: {rfm['recency'].median():.0f} days")
print(f"  Frequency - Mean: {rfm['frequency'].mean():.2f}, Max: {rfm['frequency'].max()}")
print(f"  Monetary  - Mean: R${rfm['monetary'].mean():.2f}, Median: R${rfm['monetary'].median():.2f}")

# ============================================================================
# 2. SCORE RFM (Quintiles 1-5)
# ============================================================================
print("\n[2/4] Assigning RFM scores...")

# For Recency: lower is better → reverse scoring
rfm['R_score'] = pd.qcut(rfm['recency'], q=5, labels=[5, 4, 3, 2, 1], duplicates='drop')
# For Frequency & Monetary: higher is better
rfm['F_score'] = pd.qcut(rfm['frequency'].rank(method='first'), q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')
rfm['M_score'] = pd.qcut(rfm['monetary'], q=5, labels=[1, 2, 3, 4, 5], duplicates='drop')

rfm['R_score'] = rfm['R_score'].astype(int)
rfm['F_score'] = rfm['F_score'].astype(int)
rfm['M_score'] = rfm['M_score'].astype(int)
rfm['RFM_score'] = rfm['R_score'] * 100 + rfm['F_score'] * 10 + rfm['M_score']
rfm['RFM_total'] = rfm['R_score'] + rfm['F_score'] + rfm['M_score']

# ============================================================================
# 3. SEGMENT CUSTOMERS
# ============================================================================
print("\n[3/4] Assigning customer segments...")

def assign_segment(row):
    r, f, m = row['R_score'], row['F_score'], row['M_score']
    if r >= 4 and f >= 4 and m >= 4:
        return 'Champions'
    elif r >= 3 and f >= 3 and m >= 3:
        return 'Loyal Customers'
    elif r >= 4 and f <= 2:
        return 'New Customers'
    elif r >= 3 and f >= 1 and m >= 2:
        return 'Potential Loyalists'
    elif r <= 2 and f >= 3 and m >= 3:
        return 'At Risk'
    elif r <= 2 and f >= 4:
        return 'Cant Lose Them'
    elif r <= 2 and f <= 2 and m <= 2:
        return 'Lost'
    elif r == 3 and f <= 2:
        return 'About to Sleep'
    elif r <= 2 and f <= 2 and m >= 3:
        return 'Hibernating'
    else:
        return 'Need Attention'

rfm['segment'] = rfm.apply(assign_segment, axis=1)

segment_summary = rfm.groupby('segment').agg(
    customers=('customer_unique_id', 'count'),
    avg_recency=('recency', 'mean'),
    avg_frequency=('frequency', 'mean'),
    avg_monetary=('monetary', 'mean'),
    total_revenue=('monetary', 'sum')
).sort_values('total_revenue', ascending=False).reset_index()

segment_summary['pct'] = (segment_summary['customers'] / len(rfm) * 100).round(1)

print("\n  Segment Distribution:")
print("  " + "-" * 80)
for _, row in segment_summary.iterrows():
    print(f"  {row['segment']:22s} | {row['customers']:>6,} ({row['pct']:>5.1f}%) | "
          f"R:{row['avg_recency']:>5.0f}d  F:{row['avg_frequency']:>.1f}  "
          f"M:R${row['avg_monetary']:>8.2f}")

# ============================================================================
# 4. VISUALIZATIONS
# ============================================================================
print("\n[4/4] Creating visualizations...")

fig, axes = plt.subplots(2, 2, figsize=(16, 12))
fig.suptitle('RFM Customer Segmentation Analysis', fontsize=16, fontweight='bold', y=1.02)

# 4a: Segment distribution (treemap-style bar)
ax = axes[0, 0]
seg_sorted = segment_summary.sort_values('customers', ascending=True)
colors_seg = plt.cm.Set2(np.linspace(0, 1, len(seg_sorted)))
ax.barh(range(len(seg_sorted)), seg_sorted['customers'], color=colors_seg, alpha=0.85)
ax.set_yticks(range(len(seg_sorted)))
ax.set_yticklabels(seg_sorted['segment'], fontsize=10)
ax.set_title('Customers by Segment', fontweight='bold')
ax.set_xlabel('Customer Count')
for i, (_, row) in enumerate(seg_sorted.iterrows()):
    ax.text(row['customers'] + 50, i, f"{row['pct']:.1f}%", va='center', fontsize=9)

# 4b: Revenue by segment
ax = axes[0, 1]
rev_sorted = segment_summary.sort_values('total_revenue', ascending=True)
ax.barh(range(len(rev_sorted)), rev_sorted['total_revenue'], color=colors_seg, alpha=0.85)
ax.set_yticks(range(len(rev_sorted)))
ax.set_yticklabels(rev_sorted['segment'], fontsize=10)
ax.set_title('Revenue by Segment', fontweight='bold')
ax.set_xlabel('Total Revenue (R$)')
from matplotlib.ticker import FuncFormatter
ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f'R${x/1e6:.1f}M'))

# 4c: RFM Score Distribution
ax = axes[1, 0]
ax.hist(rfm['RFM_total'], bins=range(3, 16), color=COLORS[0], alpha=0.8, edgecolor='white', rwidth=0.85)
ax.set_title('RFM Total Score Distribution', fontweight='bold')
ax.set_xlabel('RFM Score (R+F+M)')
ax.set_ylabel('Customer Count')

# 4d: Recency vs Monetary scatter
ax = axes[1, 1]
sample = rfm.sample(min(5000, len(rfm)), random_state=42)
segment_colors_map = {seg: plt.cm.Set2(i/len(segment_summary))
                      for i, seg in enumerate(segment_summary['segment'])}
for seg in segment_summary['segment']:
    mask = sample['segment'] == seg
    ax.scatter(sample.loc[mask, 'recency'], sample.loc[mask, 'monetary'],
               alpha=0.4, s=15, label=seg, color=segment_colors_map[seg])
ax.set_title('Recency vs Monetary (sampled)', fontweight='bold')
ax.set_xlabel('Recency (days)')
ax.set_ylabel('Monetary (R$)')
ax.legend(fontsize=7, loc='upper right', ncol=2)

plt.tight_layout()
plt.savefig('assets/eda_09_rfm_analysis.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print("  Saved: eda_09_rfm_analysis.png")

# ── Save RFM Data ────────────────────────────────────────────────────────────
rfm.to_csv('data/processed/rfm_segments.csv', index=False)
segment_summary.to_csv('data/processed/rfm_segment_summary.csv', index=False)
print(f"\nSaved: rfm_segments.csv ({rfm.shape})")
print(f"Saved: rfm_segment_summary.csv")
print("=" * 60)
