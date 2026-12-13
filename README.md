# Bank Customer Churn Analysis

**Domain:** Banking and Finance | **Project No.:** 8  
**Author:** Amol Srivastava  
**Technology Stack:** Python (Pandas, NumPy, Matplotlib), Oracle SQL, Power BI, Git/GitHub

---

## Problem Statement
Retail banks lose high-value deposit balances and recurring fee revenue when customers quietly attrite across specific product tiers, age groups, and regional markets. Raw CRM extracts frequently contain missing geography fields, unrealistic age outliers, negative balance glitches, and duplicate customer records, while legitimate zero-balance accounts must be separated from data errors. This project builds an end-to-end churn analytics workflow using Python EDA, Oracle SQL segment queries, manual multi-segment reconciliation, and Power BI visualization.

## KPI Definitions

| KPI / Segment | Definition |
|---|---|
| **Total Clean Customers** | Unique validated customer accounts after deduplication and anomaly quarantine |
| **Churned Customers** | Count of clean customers with `exited = 1` |
| **Churn Rate %** | `(Churned Customers / Total Clean Customers) × 100` |
| **Balance at Risk** | Total deposit balance (`balance`) held by churned customers (`exited = 1`) |
| **Zero-Balance Customers** | Valid customers with `balance = $0.00` (flagged via `is_zero_balance = 1` and tracked separately) |
| **Quarantined Records** | Anomalous customer rows excluded due to missing geography, age outliers (`<18` or `>95`), or negative balance |

---

## Star-Schema / ER Diagram

```mermaid
erDiagram
    DIM_GEOGRAPHIES ||--o{ CUSTOMERS : "located in"
    DIM_PRODUCT_TIERS ||--o{ CUSTOMERS : "holds"
    DIM_GEOGRAPHIES {
        varchar2 geography PK
        varchar2 country_code
        varchar2 market_tier
    }
    DIM_PRODUCT_TIERS {
        number num_of_products PK
        varchar2 product_bundle
        varchar2 cross_sell_level
    }
    CUSTOMERS {
        number customer_id PK
        number credit_score
        varchar2 geography FK
        varchar2 gender
        number age
        number tenure
        number balance
        number num_of_products FK
        number has_cr_card
        number is_active_member
        number estimated_salary
        number exited
    }
    QUARANTINED_CUSTOMERS {
        number customer_id PK
        varchar2 raw_geography
        varchar2 gender
        number age
        number balance
        number num_of_products
        number exited
        varchar2 issue_reason
    }
```

---

## Data Source
`generate_data.py` builds a reproducible synthetic bank churn dataset (`seed = 42`, `10,025` raw rows across `France`, `Germany`, and `Spain`) modeled on standard retail banking churn attributes, with injected edge cases for zero-balance accounts, missing geography, age outliers, negative balances, and duplicate `customer_id`s.

## How to Run
1. `pip install -r requirements.txt`
2. `python3 generate_data.py`
3. `python3 clean_analyze.py`
4. `python3 generate_visuals.py`
5. In Oracle SQL Developer, run in order: `oracle_setup.sql`, `output/insert_data.sql`, `oracle_queries.sql`
6. Follow `PowerBI_Guide.md` to build `Bank_Customer_Churn_Dashboard.pbix`

---

## Key Test Cases & Cleaning Results

| Test Case | Handling Rule | Observed Result |
|---|---|---|
| **Duplicate `customer_id`** | Deduplicated keeping first row | **25** duplicates removed |
| **Missing geography** | Blank / whitespace / `NULL` geography quarantined | **45** rows quarantined |
| **Age outliers** | Ages `< 18` or `> 95` quarantined | **32** rows quarantined |
| **Negative balances** | Balances `< 0` quarantined | **15** rows quarantined |
| **Zero-balance customers** | Validated & flagged (`is_zero_balance = 1`), kept in analysis | **3,613** customers (`18.93%` churn rate) |
| **Manual check (3 segments)** | Pure-Python loop vs Pandas across Age Band, Geography & Product Count | **11 of 11 PASS** (`output/manual_verification.csv`) |

---

## Results & Top 3 Churn Drivers

- **Overall Portfolio:** **9,908** clean customers | **2,387** churned | **24.09%** overall churn rate | **$199.35M** balance at risk.
- **By Age Band:** `18-29` (**13.47%**), `30-44` (**18.16%**), `45-59` (**41.49%**), `60+` (**27.72%**).
- **By Geography:** `Germany` (**34.05%**), `Spain` (**20.83%**), `France` (**20.65%**).
- **By Product Count:** `1` product (**30.02%**), `2` products (**10.89%**), `3` products (**83.62%**), `4` products (**88.64%**).

### Top 3 Churn Drivers Explained
1. **Product Over-Bundling (`3–4` Products):** Customers holding 3 products (`83.62%` churn) or 4 products (`88.64%` churn) experience nearly **8×** the churn of dual-product holders (`10.89%`), signaling fee fatigue or mis-sold add-ons beyond 2 core products.
2. **Pre-Retirement Age Segment (`45–59`):** Customers aged `45–59` churn at **41.49%** (accounting for `1,144` of all `2,387` exits and **$92.69M** in balance at risk), making mid-to-late career wealth/rate competition the largest demographic loss channel.
3. **Germany Market & Inactive Accounts:** `Germany` (`34.05%` churn, **$96.88M** balance at risk) churns over **1.6×** higher than `France` (`20.65%`) and `Spain` (`20.83%`), compounded by inactive members churning at **27.94%** vs **20.58%** for active members.

---

## Acceptance Criteria Check

| Criteria | Verification |
|---|---|
| Churn rate by age, geography, and product count correct | Verified across Pandas, pure-Python loop (`11/11 PASS`), and Oracle SQL views (`v_churn_by_age_band`, `v_churn_by_geography`, `v_churn_by_product_count`) |
| Top 3 churn drivers explained in summary | Documented above and in `Project_Report.pdf` |
| Zero-balance, missing geography & age outliers handled | Documented in `output/data_quality_report.txt` and `output/quarantined_customers.csv` |
