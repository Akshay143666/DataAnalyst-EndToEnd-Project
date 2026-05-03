"""
==============================================================================
 05_cohort_analysis.py — Monthly Cohort Retention Analysis
==============================================================================
 Project  : RetailPulse
 Input    : data/processed/retail_pulse_clean.csv
 Output   : data/processed/cohort_retention.csv, assets/eda_10_cohort_*.png
==============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-whitegrid')

print("=" * 60)
print(" RetailPulse - Cohort Retention Analysis")
print("=" * 60)

df = pd.read_csv('data/processed/retail_pulse_clean.csv',
                 parse_dates=['order_purchase_timestamp'])
delivered = df[df['order_status'] == 'delivered'].copy()

# ============================================================================
# 1. BUILD COHORTS
# ============================================================================
print("\n[1/3] Building monthly cohorts...")

# First purchase month per customer
delivered['order_month_period'] = delivered['order_purchase_timestamp'].dt.to_period('M')
first_purchase = (delivered.groupby('customer_unique_id')['order_month_period']
                  .min().reset_index().rename(columns={'order_month_period': 'cohort_month'}))

delivered = delivered.merge(first_purchase, on='customer_unique_id')

# Cohort index (months since first purchase)
delivered['cohort_index'] = (
    (delivered['order_month_period'] - delivered['cohort_month']).apply(lambda x: x.n)
)

print(f"  Total customers: {delivered['customer_unique_id'].nunique():,}")
print(f"  Cohort range: {delivered['cohort_month'].min()} to {delivered['cohort_month'].max()}")

# ============================================================================
# 2. COHORT RETENTION TABLE
# ============================================================================
print("\n[2/3] Computing retention matrix...")

# Count unique customers per cohort and cohort_index
cohort_data = (delivered.groupby(['cohort_month', 'cohort_index'])
               .agg(n_customers=('customer_unique_id', 'nunique'))
               .reset_index())

# Pivot to create retention matrix
cohort_pivot = cohort_data.pivot(index='cohort_month', columns='cohort_index', values='n_customers')

# Cohort sizes
cohort_sizes = cohort_pivot[0]

# Retention rate
retention = cohort_pivot.divide(cohort_sizes, axis=0) * 100

# Trim to reasonable window (first 12 months)
retention = retention.iloc[:, :13]
retention = retention.dropna(how='all')

# Filter to cohorts with enough data (at least 3 months)
retention = retention[retention.notna().sum(axis=1) >= 3]

print(f"  Cohorts analyzed: {len(retention)}")
print(f"  Max retention window: {retention.shape[1] - 1} months")
print(f"  Avg Month-1 retention: {retention[1].mean():.1f}%")

# ============================================================================
# 3. VISUALIZATIONS
# ============================================================================
print("\n[3/3] Creating visualizations...")

fig, axes = plt.subplots(2, 1, figsize=(16, 14))
fig.suptitle('Cohort Retention Analysis', fontsize=16, fontweight='bold', y=1.01)

# 3a: Retention Heatmap
ax = axes[0]
display_ret = retention.copy()
display_ret.index = display_ret.index.astype(str)
sns.heatmap(display_ret, annot=True, fmt='.0f', cmap='YlOrRd_r', ax=ax,
            linewidths=0.5, cbar_kws={'label': 'Retention %'},
            annot_kws={'fontsize': 7}, vmin=0, vmax=100)
ax.set_title('Monthly Cohort Retention Rate (%)', fontweight='bold', fontsize=13)
ax.set_xlabel('Months Since First Purchase')
ax.set_ylabel('Cohort (First Purchase Month)')

# 3b: Average retention curve
ax = axes[1]
avg_retention = retention.mean()
ax.plot(avg_retention.index, avg_retention.values, 'o-', color='#2E86AB',
        linewidth=2.5, markersize=8, label='Avg Retention')
ax.fill_between(avg_retention.index, avg_retention.values, alpha=0.15, color='#2E86AB')
ax.set_title('Average Retention Curve', fontweight='bold', fontsize=13)
ax.set_xlabel('Months Since First Purchase')
ax.set_ylabel('Retention Rate (%)')
ax.set_ylim(0, max(105, avg_retention.max() * 1.1))

# Annotate each point
for x, y in zip(avg_retention.index, avg_retention.values):
    if not np.isnan(y):
        ax.annotate(f'{y:.1f}%', (x, y), textcoords="offset points",
                    xytext=(0, 12), ha='center', fontsize=9, fontweight='bold')

ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)

plt.tight_layout()
plt.savefig('assets/eda_10_cohort_analysis.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print("  Saved: eda_10_cohort_analysis.png")

# ── Save cohort data ─────────────────────────────────────────────────────────
retention.to_csv('data/processed/cohort_retention.csv')
print(f"\nSaved: cohort_retention.csv")

# ── Summary ───────────────────────────────────────────────────────────────────
print("\n  Key Insights:")
if 1 in avg_retention.index:
    print(f"  - Month-1 avg retention: {avg_retention[1]:.1f}%")
if 3 in avg_retention.index:
    print(f"  - Month-3 avg retention: {avg_retention[3]:.1f}%")
if 6 in avg_retention.index:
    print(f"  - Month-6 avg retention: {avg_retention[6]:.1f}%")

# Best/worst cohorts
if len(retention) > 0 and 1 in retention.columns:
    best_cohort = retention[1].idxmax()
    worst_cohort = retention[1].idxmin()
    print(f"  - Best M1 retention cohort: {best_cohort} ({retention.loc[best_cohort, 1]:.1f}%)")
    print(f"  - Worst M1 retention cohort: {worst_cohort} ({retention.loc[worst_cohort, 1]:.1f}%)")

print("=" * 60)
