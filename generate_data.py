"""Generate synthetic Bank Customer Churn dataset with deliberate data-quality test cases."""

import os
import numpy as np
import pandas as pd


def main() -> None:
    os.makedirs("data", exist_ok=True)
    os.makedirs("output", exist_ok=True)
    rng = np.random.default_rng(42)

    # Dimension table: Geographies
    geographies = pd.DataFrame({
        "geography": ["France", "Germany", "Spain"],
        "country_code": ["FR", "DE", "ES"],
        "market_tier": ["Core", "Expansion", "Core"],
    })

    # Dimension table: Product Tiers
    product_tiers = pd.DataFrame({
        "num_of_products": [1, 2, 3, 4],
        "product_bundle": ["Single Product", "Dual Product", "Multi-Product", "Full Suite"],
        "cross_sell_level": ["Low", "Optimal", "High", "Saturated"],
    })

    # Fact table: 10,000 base bank customers
    n = 10000
    customer_ids = np.arange(15600001, 15600001 + n)
    geo_col = rng.choice(["France", "Germany", "Spain"], size=n, p=[0.50, 0.25, 0.25])
    gender_col = rng.choice(["Female", "Male"], size=n, p=[0.46, 0.54])
    age_col = np.clip(rng.normal(loc=39.0, scale=10.5, size=n).round().astype(int), 18, 85)
    tenure_col = rng.integers(0, 11, size=n)
    credit_score_col = np.clip(rng.normal(loc=650, scale=95, size=n).round().astype(int), 350, 850)
    num_products_col = rng.choice([1, 2, 3, 4], size=n, p=[0.50, 0.45, 0.035, 0.015])
    has_cr_card_col = rng.choice([0, 1], size=n, p=[0.29, 0.71])
    is_active_col = rng.choice([0, 1], size=n, p=[0.48, 0.52])
    salary_col = np.round(rng.uniform(12000, 199000, size=n), 2)

    # Edge case 1: Realistic zero-balance customers (~35% of France/Spain, ~0% of Germany)
    balance_col = np.round(rng.normal(loc=118000, scale=32000, size=n), 2)
    balance_col = np.clip(balance_col, 15000, 250000)
    zero_mask = (
        ((geo_col != "Germany") & (rng.random(n) < 0.48))
        | ((geo_col == "Germany") & (rng.random(n) < 0.04))
    )
    balance_col[zero_mask] = 0.0

    # Churn probability driven by Product Count, Age, Geography, Active Status, and Zero Balance
    exited_col = np.zeros(n, dtype=int)
    for i in range(n):
        p = 0.11
        # Driver 1: Product count (3-4 products surge; 2 products stickiest)
        if num_products_col[i] == 4:
            p = 0.88
        elif num_products_col[i] == 3:
            p = 0.74
        elif num_products_col[i] == 2:
            p *= 0.48
        else:
            p *= 1.35

        # Driver 2: Age (45-59 peak churn window)
        if 45 <= age_col[i] <= 59:
            p *= 2.55
        elif age_col[i] >= 60:
            p *= 1.75
        elif age_col[i] < 30:
            p *= 0.65

        # Driver 3: Geography (Germany elevated churn) & Inactive status
        if geo_col[i] == "Germany":
            p *= 1.65
        if is_active_col[i] == 0:
            p *= 1.55
        if balance_col[i] == 0.0:
            p *= 0.82
        if gender_col[i] == "Female":
            p *= 1.15

        p = min(max(p, 0.02), 0.94)
        exited_col[i] = 1 if rng.random() < p else 0

    customers = pd.DataFrame({
        "customer_id": customer_ids,
        "credit_score": credit_score_col,
        "geography": geo_col,
        "gender": gender_col,
        "age": age_col,
        "tenure": tenure_col,
        "balance": balance_col,
        "num_of_products": num_products_col,
        "has_cr_card": has_cr_card_col,
        "is_active_member": is_active_col,
        "estimated_salary": salary_col,
        "exited": exited_col,
    })

    # Edge case 2: Missing geography (~45 rows)
    miss_geo_idx = rng.choice(n, size=45, replace=False)
    customers.loc[miss_geo_idx, "geography"] = rng.choice(["", "   ", np.nan], size=45)

    # Edge case 3: Age outliers (< 18 or > 95) (~32 rows)
    rem_idx = np.setdiff1d(np.arange(n), miss_geo_idx)
    age_out_idx = rng.choice(rem_idx, size=32, replace=False)
    customers.loc[age_out_idx[:16], "age"] = rng.integers(8, 17, size=16)
    customers.loc[age_out_idx[16:], "age"] = rng.integers(105, 145, size=16)

    # Edge case 4: Negative balance anomalies (~15 rows)
    rem_idx = np.setdiff1d(rem_idx, age_out_idx)
    neg_bal_idx = rng.choice(rem_idx, size=15, replace=False)
    customers.loc[neg_bal_idx, "balance"] = np.round(rng.uniform(-8500, -100, size=15), 2)

    # Edge case 5: Duplicate customer_id rows (25 duplicates)
    dup_rows = customers.sample(n=25, random_state=7)
    customers_raw = pd.concat([customers, dup_rows], ignore_index=True)
    customers_raw = customers_raw.sample(frac=1.0, random_state=19).reset_index(drop=True)

    geographies.to_csv("data/geographies.csv", index=False)
    product_tiers.to_csv("data/product_tiers.csv", index=False)
    customers_raw.to_csv("data/bank_churn_raw.csv", index=False)

    print(
        f"Generated: geographies={len(geographies)}, product_tiers={len(product_tiers)}, "
        f"bank_churn_raw={len(customers_raw)}"
    )


if __name__ == "__main__":
    main()
