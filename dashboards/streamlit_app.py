"""
==============================================================================
 RetailPulse — Interactive Streamlit Dashboard
==============================================================================
 Run: streamlit run dashboards/streamlit_app.py
==============================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="RetailPulse Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .main {background-color: #0E1117;}
    .metric-card {
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
        border-radius: 12px; padding: 20px; text-align: center;
        border: 1px solid #2a2a4a; margin: 5px;
    }
    .metric-value {font-size: 28px; font-weight: 700; color: #00d4ff;}
    .metric-label {font-size: 13px; color: #8892b0; margin-top: 5px;}
    .metric-delta {font-size: 12px; margin-top: 3px;}
    .section-header {
        font-size: 22px; font-weight: 600; color: #ccd6f6;
        border-bottom: 2px solid #2E86AB; padding-bottom: 8px; margin: 20px 0 15px 0;
    }
    div[data-testid="stSidebar"] {background: linear-gradient(180deg, #0a192f 0%, #112240 100%);}
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    proc = os.path.join(base, 'data', 'processed')

    df = pd.read_csv(os.path.join(proc, 'retail_pulse_clean.csv'),
                     parse_dates=['order_purchase_timestamp'])
    df = df[df['order_status'] == 'delivered'].copy()

    rfm = pd.read_csv(os.path.join(proc, 'rfm_segments.csv'))

    forecast = None
    fp = os.path.join(proc, 'forecast_results.csv')
    if os.path.exists(fp):
        forecast = pd.read_csv(fp, parse_dates=['date'])

    return df, rfm, forecast

df, rfm, forecast = load_data()

# ── Sidebar Filters ──────────────────────────────────────────────────────────
st.sidebar.image("https://img.icons8.com/fluency/96/combo-chart.png", width=60)
st.sidebar.title("RetailPulse")
st.sidebar.markdown("---")

# Date filter
min_date = df['order_purchase_timestamp'].min().date()
max_date = df['order_purchase_timestamp'].max().date()
date_range = st.sidebar.date_input("Date Range", [min_date, max_date],
                                    min_value=min_date, max_value=max_date)

# State filter
all_states = sorted(df['customer_state'].dropna().unique())
selected_states = st.sidebar.multiselect("Customer State", all_states, default=[])

# Category filter
all_cats = sorted(df['product_category_english'].dropna().unique())
selected_cats = st.sidebar.multiselect("Product Category", all_cats, default=[])

# Apply filters
filtered = df.copy()
if len(date_range) == 2:
    filtered = filtered[
        (filtered['order_purchase_timestamp'].dt.date >= date_range[0]) &
        (filtered['order_purchase_timestamp'].dt.date <= date_range[1])
    ]
if selected_states:
    filtered = filtered[filtered['customer_state'].isin(selected_states)]
if selected_cats:
    filtered = filtered[filtered['product_category_english'].isin(selected_cats)]

st.sidebar.markdown("---")
st.sidebar.metric("Filtered Records", f"{len(filtered):,}")

# ── Navigation ────────────────────────────────────────────────────────────────
page = st.sidebar.radio("Navigate", [
    "📊 Executive Overview",
    "👥 Customer Intelligence",
    "🚚 Operations & Delivery",
    "🔮 Forecasting"
])

# ===========================================================================
# PAGE 1: EXECUTIVE OVERVIEW
# ===========================================================================
if page == "📊 Executive Overview":
    st.title("📊 Executive Overview")
    st.markdown("Real-time KPI monitoring for e-commerce performance")

    # ── KPI Cards ─────────────────────────────────────────────────────────
    total_revenue = filtered['total_item_value'].sum()
    total_orders = filtered['order_id'].nunique()
    total_customers = filtered['customer_unique_id'].nunique()
    aov = filtered.groupby('order_id')['total_item_value'].sum().mean()
    avg_review = filtered['review_score'].mean()

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Total Revenue", f"R$ {total_revenue:,.0f}")
    c2.metric("Total Orders", f"{total_orders:,}")
    c3.metric("Unique Customers", f"{total_customers:,}")
    c4.metric("Avg Order Value", f"R$ {aov:,.2f}")
    c5.metric("Avg Review Score", f"{avg_review:.2f} ⭐")

    st.markdown("---")

    # ── Revenue Trend ─────────────────────────────────────────────────────
    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown('<div class="section-header">Monthly Revenue Trend</div>',
                    unsafe_allow_html=True)
        monthly = (filtered.groupby('order_year_month')
                   .agg(revenue=('total_item_value', 'sum'),
                        orders=('order_id', 'nunique'))
                   .reset_index().sort_values('order_year_month'))

        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Bar(x=monthly['order_year_month'], y=monthly['revenue'],
                   name='Revenue', marker_color='#2E86AB', opacity=0.7),
            secondary_y=False)
        fig.add_trace(
            go.Scatter(x=monthly['order_year_month'], y=monthly['orders'],
                       name='Orders', line=dict(color='#F18F01', width=2),
                       mode='lines+markers'),
            secondary_y=True)
        fig.update_layout(
            template='plotly_dark', height=400, showlegend=True,
            legend=dict(orientation='h', y=1.12),
            yaxis=dict(title='Revenue (R$)'),
            yaxis2=dict(title='Orders'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Top Categories</div>',
                    unsafe_allow_html=True)
        cat_rev = (filtered.groupby('product_category_english')['total_item_value']
                   .sum().sort_values(ascending=False).head(10).reset_index())
        cat_rev.columns = ['Category', 'Revenue']
        fig = px.bar(cat_rev, x='Revenue', y='Category', orientation='h',
                     color='Revenue', color_continuous_scale='Blues')
        fig.update_layout(template='plotly_dark', height=400, showlegend=False,
                         coloraxis_showscale=False, yaxis=dict(autorange='reversed'))
        st.plotly_chart(fig, use_container_width=True)

    # ── Geographic & Payment ──────────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Revenue by State</div>',
                    unsafe_allow_html=True)
        state_rev = (filtered.groupby('customer_state')['total_item_value']
                     .sum().sort_values(ascending=False).head(10).reset_index())
        state_rev.columns = ['State', 'Revenue']
        fig = px.bar(state_rev, x='State', y='Revenue',
                     color='Revenue', color_continuous_scale='Tealgrn')
        fig.update_layout(template='plotly_dark', height=350, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Payment Methods</div>',
                    unsafe_allow_html=True)
        pay_dist = (filtered.groupby('payment_type_primary')['order_id']
                    .nunique().reset_index())
        pay_dist.columns = ['Payment', 'Orders']
        fig = px.pie(pay_dist, values='Orders', names='Payment',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     hole=0.4)
        fig.update_layout(template='plotly_dark', height=350)
        st.plotly_chart(fig, use_container_width=True)

# ===========================================================================
# PAGE 2: CUSTOMER INTELLIGENCE
# ===========================================================================
elif page == "👥 Customer Intelligence":
    st.title("👥 Customer Intelligence")

    # ── RFM Segment Distribution ──────────────────────────────────────────
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">RFM Customer Segments</div>',
                    unsafe_allow_html=True)
        seg_dist = rfm['segment'].value_counts().reset_index()
        seg_dist.columns = ['Segment', 'Customers']
        fig = px.bar(seg_dist, x='Customers', y='Segment', orientation='h',
                     color='Customers', color_continuous_scale='Viridis')
        fig.update_layout(template='plotly_dark', height=400, coloraxis_showscale=False,
                         yaxis=dict(categoryorder='total ascending'))
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Revenue by Segment</div>',
                    unsafe_allow_html=True)
        seg_rev = rfm.groupby('segment')['monetary'].sum().sort_values(ascending=False).reset_index()
        seg_rev.columns = ['Segment', 'Revenue']
        fig = px.pie(seg_rev, values='Revenue', names='Segment',
                     color_discrete_sequence=px.colors.qualitative.Pastel, hole=0.35)
        fig.update_layout(template='plotly_dark', height=400)
        st.plotly_chart(fig, use_container_width=True)

    # ── RFM Scatter ───────────────────────────────────────────────────────
    st.markdown('<div class="section-header">Customer Landscape: Recency vs Monetary</div>',
                unsafe_allow_html=True)
    sample = rfm.sample(min(5000, len(rfm)), random_state=42)
    fig = px.scatter(sample, x='recency', y='monetary', color='segment',
                     size='frequency', size_max=12, opacity=0.6,
                     labels={'recency': 'Recency (days)', 'monetary': 'Monetary (R$)'},
                     color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(template='plotly_dark', height=500)
    st.plotly_chart(fig, use_container_width=True)

    # ── RFM Stats Table ──────────────────────────────────────────────────
    st.markdown('<div class="section-header">Segment Summary Statistics</div>',
                unsafe_allow_html=True)
    seg_summary = rfm.groupby('segment').agg(
        customers=('customer_unique_id', 'count'),
        avg_recency=('recency', 'mean'),
        avg_frequency=('frequency', 'mean'),
        avg_monetary=('monetary', 'mean'),
        total_revenue=('monetary', 'sum')
    ).sort_values('total_revenue', ascending=False).reset_index()
    seg_summary['avg_recency'] = seg_summary['avg_recency'].round(0)
    seg_summary['avg_frequency'] = seg_summary['avg_frequency'].round(2)
    seg_summary['avg_monetary'] = seg_summary['avg_monetary'].round(2)
    seg_summary['total_revenue'] = seg_summary['total_revenue'].round(0)
    st.dataframe(seg_summary, use_container_width=True, hide_index=True)

# ===========================================================================
# PAGE 3: OPERATIONS & DELIVERY
# ===========================================================================
elif page == "🚚 Operations & Delivery":
    st.title("🚚 Operations & Delivery Performance")

    del_data = filtered.dropna(subset=['delivery_days'])

    # KPIs
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Avg Delivery Days", f"{del_data['delivery_days'].mean():.1f}")
    c2.metric("Median Delivery", f"{del_data['delivery_days'].median():.0f} days")
    c3.metric("Late Delivery Rate", f"{del_data['is_late_delivery'].mean()*100:.1f}%")
    c4.metric("Avg Review Score", f"{del_data['review_score'].mean():.2f}")

    st.markdown("---")

    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Delivery Time Distribution</div>',
                    unsafe_allow_html=True)
        fig = px.histogram(del_data[del_data['delivery_days'] <= 60], x='delivery_days',
                          nbins=50, color_discrete_sequence=['#2E86AB'])
        fig.update_layout(template='plotly_dark', height=350,
                         xaxis_title='Delivery Days', yaxis_title='Count')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Late Delivery Rate by State</div>',
                    unsafe_allow_html=True)
        late_state = (del_data.groupby('customer_state')['is_late_delivery']
                      .mean().sort_values(ascending=False).head(10) * 100).reset_index()
        late_state.columns = ['State', 'Late %']
        fig = px.bar(late_state, x='State', y='Late %',
                     color='Late %', color_continuous_scale='Reds')
        fig.update_layout(template='plotly_dark', height=350, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    # Delivery vs Review Score
    st.markdown('<div class="section-header">Delivery Time vs Customer Satisfaction</div>',
                unsafe_allow_html=True)
    rev_del = del_data.dropna(subset=['review_score']).copy()
    rev_del['delivery_bucket'] = pd.cut(rev_del['delivery_days'],
        bins=[0, 7, 14, 21, 30, 100],
        labels=['0-7d', '8-14d', '15-21d', '22-30d', '30+d'])
    bucket_scores = rev_del.groupby('delivery_bucket', observed=True).agg(
        avg_score=('review_score', 'mean'), count=('order_id', 'nunique')).reset_index()
    fig = px.bar(bucket_scores, x='delivery_bucket', y='avg_score',
                 text='count', color='avg_score', color_continuous_scale='RdYlGn')
    fig.update_layout(template='plotly_dark', height=350,
                     xaxis_title='Delivery Time Bucket', yaxis_title='Avg Review Score',
                     coloraxis_showscale=False)
    fig.update_traces(textposition='outside', texttemplate='%{text:,} orders')
    st.plotly_chart(fig, use_container_width=True)

# ===========================================================================
# PAGE 4: FORECASTING
# ===========================================================================
elif page == "🔮 Forecasting":
    st.title("🔮 Revenue Forecasting")

    if forecast is not None:
        st.markdown("12-week revenue forecast using Holt-Winters Exponential Smoothing")

        # Historical weekly
        ts = df.copy()
        ts.set_index('order_purchase_timestamp', inplace=True)
        weekly = ts.resample('W')['total_item_value'].sum().reset_index()
        weekly.columns = ['date', 'revenue']

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=weekly['date'], y=weekly['revenue'],
                                  name='Historical', line=dict(color='#2E86AB', width=2)))
        fig.add_trace(go.Scatter(x=forecast['date'], y=forecast['forecasted_revenue'],
                                  name='Forecast', line=dict(color='#F18F01', width=2, dash='dash'),
                                  mode='lines+markers'))
        fig.add_trace(go.Scatter(
            x=pd.concat([forecast['date'], forecast['date'][::-1]]),
            y=pd.concat([forecast['upper_bound'], forecast['lower_bound'][::-1]]),
            fill='toself', fillcolor='rgba(241,143,1,0.1)',
            line=dict(color='rgba(0,0,0,0)'), name='Confidence Band'))
        fig.update_layout(template='plotly_dark', height=500,
                         xaxis_title='Date', yaxis_title='Weekly Revenue (R$)',
                         title='Weekly Revenue: Historical + 12-Week Forecast')
        st.plotly_chart(fig, use_container_width=True)

        # Forecast table
        st.markdown('<div class="section-header">Forecast Details</div>',
                    unsafe_allow_html=True)
        disp = forecast.copy()
        disp['date'] = disp['date'].dt.strftime('%Y-%m-%d')
        for c in ['forecasted_revenue', 'lower_bound', 'upper_bound']:
            disp[c] = disp[c].apply(lambda x: f'R$ {x:,.0f}')
        st.dataframe(disp, use_container_width=True, hide_index=True)
    else:
        st.warning("Run `notebooks/06_forecasting.py` first to generate forecast data.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.markdown("**RetailPulse** v1.0")
st.sidebar.markdown("Built by Akshay Gupta")
st.sidebar.markdown("[GitHub](https://github.com/Akshay143666) | "
                    "[LinkedIn](https://linkedin.com/in/akshay-gupta-b04974226/)")
