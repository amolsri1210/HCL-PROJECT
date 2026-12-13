# Power BI Steps — Bank Customer Churn Analysis

## 1. Load Data
Home > Get Data > Text/CSV. Load from the `output/` folder:
- `customers_fact.csv`
- `geographies_clean.csv`
- `product_tiers_clean.csv`
- `quarantined_customers.csv`

*(Alternatively: Get Data > Oracle Database and connect to `dim_geographies`, `dim_product_tiers`, `v_customers_enriched`, and `quarantined_customers`.)*

## 2. Relationships (Model View)
- `geographies_clean[geography]` (`1`) -> `customers_fact[geography]` (`*`)
- `product_tiers_clean[num_of_products]` (`1`) -> `customers_fact[num_of_products]` (`*`)
- Keep `quarantined_customers` disconnected as an independent Data Quality table.

## 3. DAX Measures (New Measure)
On **`customers_fact`**:
```DAX
Total Customers = COUNTROWS(customers_fact)
Churned Customers = CALCULATE(COUNTROWS(customers_fact), customers_fact[exited] = 1)
Churn Rate % = DIVIDE([Churned Customers], [Total Customers], 0) * 100
Zero-Balance Customers = CALCULATE(COUNTROWS(customers_fact), customers_fact[is_zero_balance] = 1)
Balance At Risk = CALCULATE(SUM(customers_fact[balance]), customers_fact[exited] = 1)
Avg Balance = AVERAGE(customers_fact[balance])
```
On **`quarantined_customers`**:
```DAX
Quarantined Rows = COUNTROWS(quarantined_customers)
```

## 4. Page 1: Churn Overview
- **KPI Cards:** `Total Customers`, `Churned Customers`, `Churn Rate %`, `Balance At Risk`, `Zero-Balance Customers`, `Quarantined Rows`
- **Clustered Column Chart:** `customers_fact[age_band]` (X) vs `[Churn Rate %]` (Y)
- **Clustered Bar Chart:** `customers_fact[geography]` (Y) vs `[Churn Rate %]` (X)
- **Clustered Column Chart:** `customers_fact[num_of_products]` (X) vs `[Churn Rate %]` (Y)
- **Clustered Bar Chart:** `customers_fact[active_status]` (Y) vs `[Churn Rate %]` (X)
- **Slicers:** `geography`, `age_band`, `num_of_products`, `active_status`, `gender`

## 5. Page 2: Segment Drill-Down
- **Matrix Visual:**
  - **Rows:** `geography` -> `age_band` -> `num_of_products`
  - **Values:** `Total Customers`, `Churned Customers`, `Churn Rate %`, `Balance At Risk`
- **Clustered Bar Chart:** `customers_fact[balance_segment]` vs `[Churn Rate %]`
- **Drill-through:** Drag `geography` and `age_band` into the **Drill through** box.

## 6. Page 3: Data Quality & Quarantine Audit
- **KPI Card:** `Quarantined Rows`
- **Clustered Bar Chart:** `quarantined_customers[issue_reason]` vs `[Quarantined Rows]`
- **Table Visual:** All columns of `quarantined_customers` (`customer_id`, `raw_geography`, `gender`, `age`, `balance`, `num_of_products`, `exited`, `issue_reason`).

Save as `Bank_Customer_Churn_Dashboard.pbix`.
