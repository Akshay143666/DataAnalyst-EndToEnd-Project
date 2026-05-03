"""
==============================================================================
 06_forecasting.py — Revenue & Demand Forecasting
==============================================================================
 Project  : RetailPulse
 Uses     : statsmodels (SARIMA-style) for time-series forecasting
 Input    : data/processed/retail_pulse_clean.csv
 Output   : data/processed/forecast_results.csv, assets/eda_11_forecast.png
==============================================================================
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from statsmodels.tsa.seasonal import seasonal_decompose
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error
import warnings
warnings.filterwarnings('ignore')

plt.style.use('seaborn-v0_8-whitegrid')
COLORS = ['#2E86AB', '#A23B72', '#F18F01', '#C73E1D']

print("=" * 60)
print(" RetailPulse - Revenue Forecasting")
print("=" * 60)

df = pd.read_csv('data/processed/retail_pulse_clean.csv',
                 parse_dates=['order_purchase_timestamp'])
delivered = df[df['order_status'] == 'delivered'].copy()

# ============================================================================
# 1. PREPARE TIME SERIES
# ============================================================================
print("\n[1/4] Preparing weekly revenue time series...")

# Weekly revenue aggregation (more data points than monthly)
delivered.set_index('order_purchase_timestamp', inplace=True)
weekly = delivered.resample('W')['total_item_value'].sum().reset_index()
weekly.columns = ['date', 'revenue']

# Remove first/last incomplete weeks
weekly = weekly.iloc[1:-1].reset_index(drop=True)
weekly.set_index('date', inplace=True)

print(f"  Weekly observations: {len(weekly)}")
print(f"  Date range: {weekly.index.min().date()} to {weekly.index.max().date()}")
print(f"  Avg weekly revenue: R$ {weekly['revenue'].mean():,.0f}")

# ============================================================================
# 2. TIME SERIES DECOMPOSITION
# ============================================================================
print("\n[2/4] Decomposing time series...")

decomposition = seasonal_decompose(weekly['revenue'], model='additive', period=4)

fig, axes = plt.subplots(4, 1, figsize=(16, 12), sharex=True)
fig.suptitle('Revenue Time Series Decomposition', fontsize=16, fontweight='bold')

components = [
    ('Observed', decomposition.observed, COLORS[0]),
    ('Trend', decomposition.trend, COLORS[1]),
    ('Seasonal', decomposition.seasonal, COLORS[2]),
    ('Residual', decomposition.resid, COLORS[3])
]
for ax, (title, data, color) in zip(axes, components):
    ax.plot(data, color=color, linewidth=1.5)
    ax.set_title(title, fontweight='bold', loc='left')
    ax.set_ylabel('R$')

plt.tight_layout()
plt.savefig('assets/eda_11_decomposition.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print("  Saved: eda_11_decomposition.png")

# ============================================================================
# 3. HOLT-WINTERS FORECASTING
# ============================================================================
print("\n[3/4] Building Holt-Winters forecast model...")

# Train/test split (last 8 weeks as test)
n_test = 8
train = weekly.iloc[:-n_test]
test = weekly.iloc[-n_test:]

print(f"  Train: {len(train)} weeks ({train.index.min().date()} to {train.index.max().date()})")
print(f"  Test:  {len(test)} weeks ({test.index.min().date()} to {test.index.max().date()})")

# Fit Holt-Winters with multiplicative seasonality
model = ExponentialSmoothing(
    train['revenue'],
    seasonal_periods=4,
    trend='add',
    seasonal='add',
    damped_trend=True
).fit(optimized=True)

# Predict on test set
test_pred = model.forecast(n_test)

# Forecast 12 weeks into the future
forecast_horizon = 12
future_pred = model.forecast(n_test + forecast_horizon)
future_only = future_pred.iloc[n_test:]

# ============================================================================
# 4. EVALUATION & VISUALIZATION
# ============================================================================
print("\n[4/4] Evaluating model...")

mae = mean_absolute_error(test['revenue'], test_pred)
mape = mean_absolute_percentage_error(test['revenue'], test_pred) * 100

print(f"  MAE:  R$ {mae:,.0f}")
print(f"  MAPE: {mape:.1f}%")
print(f"  Model quality: {'Good' if mape < 15 else 'Acceptable' if mape < 25 else 'Needs improvement'}")

# Visualization
fig, axes = plt.subplots(2, 1, figsize=(16, 10))
fig.suptitle('Revenue Forecasting Results', fontsize=16, fontweight='bold', y=1.02)

# Full view with forecast
ax = axes[0]
ax.plot(train.index, train['revenue'], color=COLORS[0], linewidth=1.5, label='Training Data')
ax.plot(test.index, test['revenue'], color=COLORS[1], linewidth=2, label='Actual (Test)', marker='o', markersize=4)
ax.plot(test.index, test_pred.values, color=COLORS[2], linewidth=2, linestyle='--',
        label='Predicted (Test)', marker='s', markersize=4)
ax.plot(future_only.index, future_only.values, color=COLORS[3], linewidth=2, linestyle=':',
        label=f'{forecast_horizon}-Week Forecast', marker='^', markersize=4)
ax.fill_between(future_only.index,
                future_only.values * 0.85, future_only.values * 1.15,
                alpha=0.15, color=COLORS[3], label='Confidence Band (+/-15%)')
ax.set_title('Weekly Revenue: Actual vs Forecast', fontweight='bold')
ax.set_ylabel('Revenue (R$)')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x/1000:.0f}K'))
ax.legend(fontsize=9)
ax.grid(True, alpha=0.3)

# Zoom into test period
ax = axes[1]
ax.plot(test.index, test['revenue'], color=COLORS[1], linewidth=2.5, label='Actual', marker='o', markersize=7)
ax.plot(test.index, test_pred.values, color=COLORS[2], linewidth=2.5, linestyle='--',
        label='Predicted', marker='s', markersize=7)
# Error bars
for i in range(len(test)):
    ax.plot([test.index[i], test.index[i]],
            [test['revenue'].iloc[i], test_pred.values[i]],
            color='gray', linewidth=1, alpha=0.5)
ax.set_title(f'Test Period Detail (MAPE: {mape:.1f}%)', fontweight='bold')
ax.set_ylabel('Revenue (R$)')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f'R${x/1000:.0f}K'))
ax.legend(fontsize=11)
ax.grid(True, alpha=0.3)

# Add metrics box
textstr = f'MAE: R$ {mae:,.0f}\nMAPE: {mape:.1f}%'
props = dict(boxstyle='round', facecolor='wheat', alpha=0.5)
ax.text(0.02, 0.95, textstr, transform=ax.transAxes, fontsize=11,
        verticalalignment='top', bbox=props)

plt.tight_layout()
plt.savefig('assets/eda_11_forecast.png', dpi=150, bbox_inches='tight', facecolor='white')
plt.close()
print("  Saved: eda_11_forecast.png")

# ── Save forecast ─────────────────────────────────────────────────────────────
forecast_df = pd.DataFrame({
    'date': future_only.index,
    'forecasted_revenue': future_only.values,
    'lower_bound': future_only.values * 0.85,
    'upper_bound': future_only.values * 1.15
})
forecast_df.to_csv('data/processed/forecast_results.csv', index=False)
print(f"\nSaved: forecast_results.csv")
print(f"  Forecasted next {forecast_horizon} weeks avg revenue: R$ {future_only.mean():,.0f}/week")
print("=" * 60)
