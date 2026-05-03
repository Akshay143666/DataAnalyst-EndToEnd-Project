<p align="center">
  <img src="https://img.icons8.com/fluency/96/combo-chart.png" alt="RetailPulse Logo" width="80"/>
</p>

<h1 align="center">RetailPulse</h1>
<h3 align="center">E-Commerce Sales & Customer Intelligence Platform</h3>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/SQL-Snowflake%20Compatible-56B4E9?logo=snowflake&logoColor=white" alt="SQL"/>
  <img src="https://img.shields.io/badge/Dashboard-Streamlit-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/Power%20BI-Ready-F2C811?logo=powerbi&logoColor=black" alt="Power BI"/>
  <img src="https://img.shields.io/badge/Status-Complete-success" alt="Status"/>
</p>

---

## 📋 Table of Contents

- [Project Overview](#-project-overview)
- [Problem Statement](#-problem-statement)
- [Dataset](#-dataset)
- [Tools & Technologies](#-tools--technologies)
- [Project Architecture](#-project-architecture)
- [Steps Performed](#-steps-performed)
- [Key Insights](#-key-insights)
- [Dashboard](#-dashboard)
- [How to Run](#-how-to-run)
- [Project Structure](#-project-structure)
- [Cloud Deployment](#-cloud-deployment)
- [Author](#-author)

---

## 🎯 Project Overview

**RetailPulse** is an end-to-end Data Analyst portfolio project that analyzes **100,000+ e-commerce transactions** to uncover sales trends, customer segments, and demand patterns — enabling data-driven decisions that reduce stock-outs, optimize marketing spend, and improve customer retention.

This project covers the **full data analytics lifecycle**: from raw data ingestion through data cleaning, exploratory analysis, advanced segmentation (RFM), cohort retention analysis, revenue forecasting, and interactive dashboarding.

---

## 🔍 Problem Statement

> *An e-commerce marketplace processes ~100K orders annually across 70+ product categories and 3,000+ sellers. Leadership needs answers to:*
>
> 1. **Which product categories and regions drive the most revenue?**
> 2. **Why are customer review scores declining in certain periods?**
> 3. **What customer segments exist and which are at risk of churning?**
> 4. **How can we reduce late deliveries and their impact on satisfaction?**
> 5. **What will revenue look like in the next 12 weeks?**

---

## 📦 Dataset

**Source**: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (Kaggle)

| Table | Rows | Description |
|-------|------|-------------|
| Orders | 99,441 | Core order data with timestamps and status |
| Order Items | 112,650 | Product-level line items with price and freight |
| Customers | 99,441 | Customer demographics and location |
| Payments | 103,886 | Payment method, installments, and values |
| Reviews | 99,224 | Customer reviews with 1-5 star ratings |
| Products | 32,951 | Product attributes and categories |
| Sellers | 3,095 | Seller location data |
| Geolocation | 1,000,163 | Brazilian zip code coordinates |
| Category Translation | 71 | Portuguese → English category names |

📄 **Full data dictionary**: [`data/data_dictionary.md`](data/data_dictionary.md)

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|------|---------|
| **Python 3.12** | Data cleaning, EDA, feature engineering, forecasting |
| **Pandas / NumPy** | Data manipulation and numerical computation |
| **Matplotlib / Seaborn** | Static visualizations (15+ charts) |
| **Plotly** | Interactive visualizations in dashboard |
| **Streamlit** | Multi-page interactive Python dashboard |
| **SQL** | Schema design, KPI queries, RFM & cohort analysis |
| **Power BI** | Enterprise dashboard (guide + DAX measures included) |
| **Statsmodels** | Holt-Winters time-series forecasting |
| **Scikit-learn** | Evaluation metrics (MAE, MAPE) |
| **Git / GitHub** | Version control |

### Cloud-Ready
SQL scripts are written in **Snowflake-compatible syntax** (CTEs, window functions, QUALIFY, NTILE). The project includes deployment guides for **Snowflake**, **BigQuery (GCP)**, and **Azure SQL**.

---

## 🏗️ Project Architecture

```
Raw Data (9 CSVs) → Data Cleaning (Python + SQL) → EDA (15+ visualizations)
                                                         ↓
                                                  Feature Engineering
                                                         ↓
                                    ┌────────────────────┼────────────────────┐
                                    ↓                    ↓                    ↓
                              RFM Segmentation    Cohort Analysis      Revenue Forecast
                                    ↓                    ↓                    ↓
                                    └────────────────────┼────────────────────┘
                                                         ↓
                                              Interactive Dashboard
                                            (Streamlit + Power BI)
                                                         ↓
                                          Business Insights & Recommendations
```

---

## 📊 Steps Performed

### 1. Data Cleaning & Preprocessing
- Loaded and merged 9 CSV files into unified dataset (114K rows, 49 columns)
- Converted 7 datetime columns, handled missing values (delivery dates, product dimensions)
- Translated Portuguese categories to English
- Engineered date features: delivery_days, is_late_delivery, order_hour_bucket, is_weekend
- Flagged price outliers using IQR method (3.58% flagged)

### 2. Exploratory Data Analysis
Generated 8 multi-panel visualizations covering:
- Monthly revenue trends and MoM growth
- Top product categories by revenue and avg price
- Customer geographic distribution (state-level)
- Payment method analysis and installment patterns
- Delivery performance and late delivery rates
- Customer review score analysis
- Order time patterns (day of week, hourly heatmap)
- Feature correlation matrix

### 3. Feature Engineering
- **Customer-level**: 18 features including total_spend, recency, avg_review, freight_ratio
- **Order-level**: 19 features including items_count, is_multi_seller, price_per_item

### 4. RFM Customer Segmentation
- Calculated Recency, Frequency, Monetary scores (quintile-based 1-5)
- Segmented 93,358 customers into 10 actionable groups
- Champions (6.9%), At Risk (14.1%), New Customers (16.1%), Lost (6.8%)

### 5. Cohort Retention Analysis
- Built monthly cohorts tracking 19 cohort groups
- Computed retention matrices showing ~0.5% month-1 retention
- Identified best/worst performing acquisition cohorts

### 6. Revenue Forecasting
- Decomposed weekly revenue time series (trend, seasonality, residual)
- Built Holt-Winters Exponential Smoothing model
- Generated 12-week forward forecast with confidence bands
- Model MAPE: 27% (interpretive, with declining data at tail)

### 7. Interactive Dashboard
- **Streamlit**: 4-page interactive dashboard with filters, KPI cards, Plotly charts
- **Power BI**: Complete design guide with DAX measures and star schema

---

## 💡 Key Insights

| # | Insight | Business Impact |
|---|---------|-----------------|
| 1 | Top 5 categories drive 35% of revenue | Diversification needed |
| 2 | Late deliveries (7.8%) tank review scores from 4.3 → 2.5 | Logistics optimization priority |
| 3 | Only 3% repeat purchase rate | Massive retention opportunity |
| 4 | Credit card installments increase AOV by 40% | Promote flexible payments |
| 5 | At-Risk segment = 14.1% of customers | Win-back campaigns needed |
| 6 | Weekend orders = 22% (underperforming) | Weekend promotions opportunity |

📄 **Full report**: [`reports/insights_report.md`](reports/insights_report.md)

---

## 🖥️ Dashboard

### Streamlit (Python)
```bash
streamlit run dashboards/streamlit_app.py
```
**Pages**: Executive Overview → Customer Intelligence → Operations & Delivery → Forecasting

### Power BI
Follow the blueprint in [`dashboards/dashboard_guide.md`](dashboards/dashboard_guide.md) — includes DAX measures, visual layouts, and theme configuration.

---

## 🚀 How to Run

### Prerequisites
- Python 3.10+
- pip package manager

### Setup
```bash
# 1. Clone the repository
git clone https://github.com/Akshay143666/RetailPulse.git
cd RetailPulse

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download dataset from Kaggle
# Option A: Kaggle API
kaggle datasets download -d olistbr/brazilian-ecommerce -p data/raw --unzip

# Option B: Manual download from https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
# Extract CSVs to data/raw/

# 4. Run the pipeline (in order)
python notebooks/01_data_cleaning.py
python notebooks/02_eda.py
python notebooks/03_feature_engineering.py
python notebooks/04_rfm_segmentation.py
python notebooks/05_cohort_analysis.py
python notebooks/06_forecasting.py

# 5. Launch dashboard
streamlit run dashboards/streamlit_app.py
```

---

## 📁 Project Structure

```
RetailPulse/
├── README.md                              # This file
├── requirements.txt                       # Python dependencies
├── .gitignore                             # Git ignore rules
│
├── data/
│   ├── raw/                               # Original Kaggle CSVs (gitignored)
│   ├── processed/                         # Cleaned datasets
│   │   ├── retail_pulse_clean.csv         # Main cleaned dataset
│   │   ├── customer_features.csv          # Customer-level features
│   │   ├── order_features.csv             # Order-level features
│   │   ├── rfm_segments.csv              # RFM segmentation results
│   │   ├── cohort_retention.csv          # Cohort retention matrix
│   │   └── forecast_results.csv          # Revenue forecast
│   └── data_dictionary.md                # Column descriptions & ERD
│
├── notebooks/
│   ├── 01_data_cleaning.py               # Data cleaning pipeline
│   ├── 02_eda.py                         # Exploratory Data Analysis
│   ├── 03_feature_engineering.py         # Feature engineering
│   ├── 04_rfm_segmentation.py           # RFM customer segmentation
│   ├── 05_cohort_analysis.py            # Cohort retention analysis
│   └── 06_forecasting.py                # Revenue forecasting
│
├── sql/
│   ├── 01_create_schema.sql              # Star schema DDL
│   ├── 02_data_cleaning.sql             # SQL cleaning queries
│   ├── 03_kpi_queries.sql               # Business KPI queries
│   ├── 04_rfm_segmentation.sql          # RFM in pure SQL
│   └── 05_cohort_analysis.sql           # Cohort analysis in SQL
│
├── dashboards/
│   ├── streamlit_app.py                  # Interactive Python dashboard
│   └── dashboard_guide.md               # Power BI design blueprint
│
├── reports/
│   ├── insights_report.md               # Business insights & recommendations
│   └── executive_summary.md             # One-page executive summary
│
└── assets/                               # Visualization exports (PNG)
    ├── eda_01_revenue_overview.png
    ├── eda_02_category_performance.png
    ├── eda_03_geographic_distribution.png
    ├── eda_04_payment_analysis.png
    ├── eda_05_delivery_performance.png
    ├── eda_06_review_analysis.png
    ├── eda_07_time_patterns.png
    ├── eda_08_correlation_matrix.png
    ├── eda_09_rfm_analysis.png
    ├── eda_10_cohort_analysis.png
    ├── eda_11_decomposition.png
    └── eda_11_forecast.png
```

---

## ☁️ Cloud Deployment

### Snowflake
- SQL scripts use Snowflake-compatible syntax (NTILE, QUALIFY, PERCENTILE_CONT)
- Load CSVs via `PUT` + `COPY INTO` or Snowpipe
- Create views from `sql/03_kpi_queries.sql` for Power BI DirectQuery

### Google BigQuery (GCP)
- Replace `DATEDIFF('day', ...)` with `DATE_DIFF(... , DAY)`
- Use `bq load` CLI to ingest CSVs

### Azure SQL / Fabric
- Deploy star schema via `01_create_schema.sql`
- Connect Power BI via Azure SQL connector
- Schedule refresh via Power BI Service

---

## 👤 Author

**Akshay Gupta** — Data Analyst | 3+ Years in Retail & E-Commerce Analytics

- 📧 akshaygupta1409@gmail.com
- 🔗 [LinkedIn](https://linkedin.com/in/akshay-gupta-b04974226/)
- 💻 [GitHub](https://github.com/Akshay143666)

---

<p align="center">
  <i>Built with ❤️ as a portfolio project demonstrating end-to-end data analytics capabilities.</i>
</p>
