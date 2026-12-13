"""Clean raw bank churn dataset, run EDA summaries, and verify 3 segments manually."""

import csv
from collections import defaultdict
import numpy as np
import pandas as pd

VALID_GEOS = {"France", "Germany", "Spain"}


def sql_quote(val: object) -> str:
    if pd.isna(val) or str(val).strip() == "":
        return "NULL"
    return "'" + str(val).strip().replace("'", "''") + "'"


def sql_num(val: object) -> str:
    if pd.isna(val):
        return "NULL"
    if isinstance(val, (int, np.integer)):
        return str(int(val))
    return f"{float(val):.2f}"


def assign_age_band(age: int) -> str:
    if age < 30:
        return "18-29 (Young Adult)"
    if age <= 44:
        return "30-44 (Mid Career)"
    if age <= 59:
        return "45-59 (Pre-Retirement)"
    return "60+ (Senior)"


def assign_balance_segment(bal: float) -> str:
    if bal == 0.0:
        return "Zero Balance ($0)"
    if bal < 75000.0:
        return "Low (<$75K)"
    if bal < 130000.0:
        return "Medium ($75K-$130K)"
    return "High ($130K+)"


def run_manual_verification(
    by_age: pd.DataFrame, by_geo: pd.DataFrame, by_prod: pd.DataFrame
) -> pd.DataFrame:
    """Recompute churn counts and rates for 3 segments via pure-Python csv.DictReader."""
    seen_ids: set[int] = set()
    age_tot: dict[str, int] = defaultdict(int)
    age_exit: dict[str, int] = defaultdict(int)
    geo_tot: dict[str, int] = defaultdict(int)
    geo_exit: dict[str, int] = defaultdict(int)
    prod_tot: dict[int, int] = defaultdict(int)
    prod_exit: dict[int, int] = defaultdict(int)

    with open("data/bank_churn_raw.csv", newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            cid = int(row["customer_id"])
            if cid in seen_ids:
                continue
            seen_ids.add(cid)

            geo = row["geography"].strip()
            if geo not in VALID_GEOS:
                continue

            age = int(float(row["age"]))
            if age < 18 or age > 95:
                continue

            bal = float(row["balance"])
            if bal < 0:
                continue

            nprod = int(row["num_of_products"])
            exited = int(row["exited"])
            aband = assign_age_band(age)

            age_tot[aband] += 1
            geo_tot[geo] += 1
            prod_tot[nprod] += 1
            if exited == 1:
                age_exit[aband] += 1
                geo_exit[geo] += 1
                prod_exit[nprod] += 1

    checks = []
    for _, r in by_age.iterrows():
        k = r["age_band"]
        mt, me = age_tot[k], age_exit[k]
        mr = round(100.0 * me / mt, 2)
        ok = mt == int(r["customers"]) and me == int(r["churned"]) and mr == float(r["churn_rate_pct"])
        checks.append(["Age Band", k, mt, int(r["customers"]), me, int(r["churned"]), mr, float(r["churn_rate_pct"]), "PASS" if ok else "FAIL"])

    for _, r in by_geo.iterrows():
        k = r["geography"]
        mt, me = geo_tot[k], geo_exit[k]
        mr = round(100.0 * me / mt, 2)
        ok = mt == int(r["customers"]) and me == int(r["churned"]) and mr == float(r["churn_rate_pct"])
        checks.append(["Geography", k, mt, int(r["customers"]), me, int(r["churned"]), mr, float(r["churn_rate_pct"]), "PASS" if ok else "FAIL"])

    for _, r in by_prod.iterrows():
        k = int(r["num_of_products"])
        mt, me = prod_tot[k], prod_exit[k]
        mr = round(100.0 * me / mt, 2)
        ok = mt == int(r["customers"]) and me == int(r["churned"]) and mr == float(r["churn_rate_pct"])
        checks.append(["Product Count", str(k), mt, int(r["customers"]), me, int(r["churned"]), mr, float(r["churn_rate_pct"]), "PASS" if ok else "FAIL"])

    return pd.DataFrame(
        checks,
        columns=[
            "segment_type",
            "segment_value",
            "manual_customers",
            "pandas_customers",
            "manual_churned",
            "pandas_churned",
            "manual_churn_pct",
            "pandas_churn_pct",
            "result",
        ],
    )


def summarize(df: pd.DataFrame, col: str) -> pd.DataFrame:
    agg = df.groupby(col, as_index=False).agg(
        customers=("customer_id", "count"),
        churned=("exited", "sum"),
        avg_balance=("balance", "mean"),
        avg_credit_score=("credit_score", "mean"),
        total_balance_at_risk=("balance", lambda s: s[df.loc[s.index, "exited"] == 1].sum()),
    )
    agg["retained"] = agg["customers"] - agg["churned"]
    agg["churn_rate_pct"] = (100.0 * agg["churned"] / agg["customers"]).round(2)
    agg["avg_balance"] = agg["avg_balance"].round(2)
    agg["avg_credit_score"] = agg["avg_credit_score"].round(1)
    agg["total_balance_at_risk"] = agg["total_balance_at_risk"].round(2)
    return agg


def main() -> None:
    geographies = pd.read_csv("data/geographies.csv")
    product_tiers = pd.read_csv("data/product_tiers.csv")
    raw = pd.read_csv("data/bank_churn_raw.csv")

    dup_count = int(raw.duplicated(subset=["customer_id"]).sum())
    df = raw.drop_duplicates(subset=["customer_id"], keep="first").copy()
    df["geography_clean"] = df["geography"].fillna("").astype(str).str.strip()

    cond_miss_geo = ~df["geography_clean"].isin(VALID_GEOS)
    cond_age_outlier = (df["age"] < 18) | (df["age"] > 95)
    cond_neg_bal = df["balance"] < 0

    df["issue_reason"] = np.select(
        [cond_miss_geo, cond_age_outlier, cond_neg_bal],
        ["Missing Geography", "Age Outlier (<18 or >95)", "Negative Balance"],
        default="",
    )

    quarantined = df[df["issue_reason"] != ""][
        ["customer_id", "geography_clean", "gender", "age", "balance", "num_of_products", "exited", "issue_reason"]
    ].rename(columns={"geography_clean": "raw_geography"}).sort_values("customer_id")

    clean = df[df["issue_reason"] == ""].copy()
    clean["geography"] = clean["geography_clean"]
    clean["age"] = clean["age"].astype(int)
    clean["age_band"] = clean["age"].map(assign_age_band)
    clean["balance_segment"] = clean["balance"].map(assign_balance_segment)
    clean["is_zero_balance"] = (clean["balance"] == 0.0).astype(int)
    clean["active_status"] = np.where(clean["is_active_member"] == 1, "Active", "Inactive")
    clean["churn_status"] = np.where(clean["exited"] == 1, "Churned", "Retained")

    # Core tables for SQL + Power BI
    customers_clean = clean[
        [
            "customer_id",
            "credit_score",
            "geography",
            "gender",
            "age",
            "tenure",
            "balance",
            "num_of_products",
            "has_cr_card",
            "is_active_member",
            "estimated_salary",
            "exited",
        ]
    ].sort_values("customer_id")

    customers_fact = clean.merge(geographies, on="geography", how="left").merge(
        product_tiers, on="num_of_products", how="left"
    )[
        [
            "customer_id",
            "credit_score",
            "geography",
            "country_code",
            "market_tier",
            "gender",
            "age",
            "age_band",
            "tenure",
            "balance",
            "balance_segment",
            "is_zero_balance",
            "num_of_products",
            "product_bundle",
            "has_cr_card",
            "is_active_member",
            "active_status",
            "estimated_salary",
            "exited",
            "churn_status",
        ]
    ].sort_values("customer_id")

    by_age = summarize(customers_fact, "age_band").sort_values("age_band")
    by_geo = summarize(customers_fact, "geography").sort_values("churn_rate_pct", ascending=False)
    by_prod = summarize(customers_fact, "num_of_products").sort_values("num_of_products")
    by_active = summarize(customers_fact, "active_status").sort_values("churn_rate_pct", ascending=False)
    by_bal = summarize(customers_fact, "balance_segment").sort_values("churn_rate_pct", ascending=False)

    zero_bal_count = int(customers_fact["is_zero_balance"].sum())
    zero_bal_churn = round(100.0 * customers_fact.loc[customers_fact["is_zero_balance"] == 1, "exited"].mean(), 2)
    overall_churn = round(100.0 * customers_fact["exited"].mean(), 2)

    report = [
        f"Raw customer rows loaded: {len(raw)}",
        f"Duplicate customer_id rows removed: {dup_count}",
        f"Quarantined anomalous rows: {len(quarantined)}",
    ]
    for reason, cnt in quarantined["issue_reason"].value_counts().items():
        report.append(f"  - {reason}: {cnt}")
    report.extend([
        f"Clean customers retained: {len(customers_fact)}",
        f"Zero-balance customers (valid & flagged): {zero_bal_count} (churn rate: {zero_bal_churn}%)",
        f"Churned customers: {int(customers_fact['exited'].sum())}",
        f"Overall churn rate: {overall_churn}%",
    ])

    verification = run_manual_verification(by_age, by_geo, by_prod)

    # Write CSV & text artifacts
    geographies.to_csv("output/geographies_clean.csv", index=False)
    product_tiers.to_csv("output/product_tiers_clean.csv", index=False)
    customers_clean.to_csv("output/customers_clean.csv", index=False)
    customers_fact.to_csv("output/customers_fact.csv", index=False)
    quarantined.to_csv("output/quarantined_customers.csv", index=False)
    by_age.to_csv("output/churn_by_age_band.csv", index=False)
    by_geo.to_csv("output/churn_by_geography.csv", index=False)
    by_prod.to_csv("output/churn_by_product_count.csv", index=False)
    by_active.to_csv("output/churn_by_active_status.csv", index=False)
    by_bal.to_csv("output/churn_by_balance_segment.csv", index=False)
    verification.to_csv("output/manual_verification.csv", index=False)

    with open("output/data_quality_report.txt", "w", encoding="utf-8") as f:
        f.write("\n".join(report) + "\n")

    # Generate Oracle SQL INSERT script
    with open("output/insert_data.sql", "w", encoding="utf-8") as f:
        f.write("SET DEFINE OFF;\n")
        for r in geographies.itertuples(index=False):
            f.write(
                f"INSERT INTO dim_geographies VALUES ({sql_quote(r.geography)}, "
                f"{sql_quote(r.country_code)}, {sql_quote(r.market_tier)});\n"
            )
        for r in product_tiers.itertuples(index=False):
            f.write(
                f"INSERT INTO dim_product_tiers VALUES ({r.num_of_products}, "
                f"{sql_quote(r.product_bundle)}, {sql_quote(r.cross_sell_level)});\n"
            )
        for r in customers_clean.itertuples(index=False):
            f.write(
                f"INSERT INTO customers VALUES ({r.customer_id}, {r.credit_score}, {sql_quote(r.geography)}, "
                f"{sql_quote(r.gender)}, {r.age}, {r.tenure}, {sql_num(r.balance)}, {r.num_of_products}, "
                f"{r.has_cr_card}, {r.is_active_member}, {sql_num(r.estimated_salary)}, {r.exited});\n"
            )
        for r in quarantined.itertuples(index=False):
            f.write(
                f"INSERT INTO quarantined_customers VALUES ({r.customer_id}, {sql_quote(r.raw_geography)}, "
                f"{sql_quote(r.gender)}, {r.age}, {sql_num(r.balance)}, {r.num_of_products}, "
                f"{r.exited}, {sql_quote(r.issue_reason)});\n"
            )
        f.write("COMMIT;\n")

    print("\n".join(report))
    print("\n--- By Age Band ---")
    print(by_age.to_string(index=False))
    print("\n--- By Geography ---")
    print(by_geo.to_string(index=False))
    print("\n--- By Product Count ---")
    print(by_prod.to_string(index=False))
    print("\n--- By Active Status ---")
    print(by_active.to_string(index=False))
    print("\n--- By Balance Segment ---")
    print(by_bal.to_string(index=False))
    print("\n--- Manual Verification (3 Segments) ---")
    print(verification.to_string(index=False))


if __name__ == "__main__":
    main()
