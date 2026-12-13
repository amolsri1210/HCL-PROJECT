-- Oracle SQL Views and Segment Churn Queries

CREATE OR REPLACE VIEW v_customers_enriched AS
SELECT c.customer_id,
       c.credit_score,
       c.geography,
       g.country_code,
       g.market_tier,
       c.gender,
       c.age,
       CASE
           WHEN c.age < 30 THEN '18-29 (Young Adult)'
           WHEN c.age <= 44 THEN '30-44 (Mid Career)'
           WHEN c.age <= 59 THEN '45-59 (Pre-Retirement)'
           ELSE '60+ (Senior)'
       END AS age_band,
       c.tenure,
       c.balance,
       CASE
           WHEN c.balance = 0 THEN 'Zero Balance ($0)'
           WHEN c.balance < 75000 THEN 'Low (<$75K)'
           WHEN c.balance < 130000 THEN 'Medium ($75K-$130K)'
           ELSE 'High ($130K+)'
       END AS balance_segment,
       CASE WHEN c.balance = 0 THEN 1 ELSE 0 END AS is_zero_balance,
       c.num_of_products,
       p.product_bundle,
       c.has_cr_card,
       c.is_active_member,
       CASE WHEN c.is_active_member = 1 THEN 'Active' ELSE 'Inactive' END AS active_status,
       c.estimated_salary,
       c.exited
FROM customers c
JOIN dim_geographies g ON g.geography = c.geography
JOIN dim_product_tiers p ON p.num_of_products = c.num_of_products;

CREATE OR REPLACE VIEW v_churn_by_age_band AS
SELECT age_band,
       COUNT(*) AS customers,
       SUM(exited) AS churned,
       COUNT(*) - SUM(exited) AS retained,
       ROUND(100 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(AVG(balance), 2) AS avg_balance
FROM v_customers_enriched
GROUP BY age_band;

CREATE OR REPLACE VIEW v_churn_by_geography AS
SELECT geography,
       COUNT(*) AS customers,
       SUM(exited) AS churned,
       COUNT(*) - SUM(exited) AS retained,
       ROUND(100 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct,
       ROUND(SUM(CASE WHEN exited = 1 THEN balance ELSE 0 END), 2) AS balance_at_risk,
       RANK() OVER (ORDER BY ROUND(100 * SUM(exited) / COUNT(*), 2) DESC) AS geo_risk_rank
FROM v_customers_enriched
GROUP BY geography;

CREATE OR REPLACE VIEW v_churn_by_product_count AS
SELECT num_of_products,
       product_bundle,
       COUNT(*) AS customers,
       SUM(exited) AS churned,
       COUNT(*) - SUM(exited) AS retained,
       ROUND(100 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM v_customers_enriched
GROUP BY num_of_products, product_bundle;

CREATE OR REPLACE VIEW v_churn_by_active_status AS
SELECT active_status,
       COUNT(*) AS customers,
       SUM(exited) AS churned,
       ROUND(100 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM v_customers_enriched
GROUP BY active_status;

CREATE OR REPLACE VIEW v_churn_by_balance_segment AS
SELECT balance_segment,
       COUNT(*) AS customers,
       SUM(exited) AS churned,
       ROUND(100 * SUM(exited) / COUNT(*), 2) AS churn_rate_pct
FROM v_customers_enriched
GROUP BY balance_segment;

CREATE OR REPLACE VIEW v_quarantine_summary AS
SELECT issue_reason,
       COUNT(*) AS quarantined_count
FROM quarantined_customers
GROUP BY issue_reason;

-- Verification & executive summary queries
SELECT COUNT(*) AS total_customers,
       SUM(exited) AS churned_customers,
       ROUND(100 * SUM(exited) / COUNT(*), 2) AS overall_churn_rate_pct,
       SUM(is_zero_balance) AS zero_balance_customers
FROM v_customers_enriched;

SELECT * FROM v_churn_by_age_band ORDER BY age_band;
SELECT * FROM v_churn_by_geography ORDER BY geo_risk_rank;
SELECT * FROM v_churn_by_product_count ORDER BY num_of_products;
SELECT * FROM v_churn_by_active_status ORDER BY churn_rate_pct DESC;
SELECT * FROM v_quarantine_summary ORDER BY quarantined_count DESC;
