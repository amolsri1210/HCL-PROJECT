"""Generate Power BI-style dashboard preview PNGs for Bank Customer Churn Analysis."""

import os
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd

plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
plt.rcParams["axes.edgecolor"] = "#D0D7DE"
plt.rcParams["axes.linewidth"] = 0.8
plt.rcParams["text.parse_math"] = False


def draw_kpi_card(ax, title: str, value: str, accent: str = "#1B365D") -> None:
    ax.set_facecolor("#FFFFFF")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#D8DEE4")
        spine.set_linewidth(1.0)
    ax.text(0.5, 0.68, value, ha="center", va="center", fontsize=16, fontweight="bold", color=accent)
    ax.text(0.5, 0.24, title, ha="center", va="center", fontsize=9, color="#57606A")


def main() -> None:
    os.makedirs("output/charts", exist_ok=True)
    df = pd.read_csv("output/customers_fact.csv")
    by_age = pd.read_csv("output/churn_by_age_band.csv").sort_values("age_band")
    by_geo = pd.read_csv("output/churn_by_geography.csv").sort_values("churn_rate_pct")
    by_prod = pd.read_csv("output/churn_by_product_count.csv").sort_values("num_of_products")
    by_act = pd.read_csv("output/churn_by_active_status.csv")
    by_bal = pd.read_csv("output/churn_by_balance_segment.csv")
    quarantined = pd.read_csv("output/quarantined_customers.csv")

    tot = len(df)
    churned = int(df["exited"].sum())
    rate = 100.0 * churned / tot
    bal_risk = df.loc[df["exited"] == 1, "balance"].sum()
    q_cnt = len(quarantined)

    # --- PAGE 1: CHURN OVERVIEW ---
    fig = plt.figure(figsize=(14.5, 8.0), facecolor="#F6F8FA")
    gs = gridspec.GridSpec(3, 5, height_ratios=[0.85, 2.0, 2.0], hspace=0.50, wspace=0.72,
                           left=0.11, right=0.96, top=0.89, bottom=0.08)
    fig.suptitle("Bank Customer Churn Analysis — Executive Overview",
                 fontsize=15, fontweight="bold", color="#1B365D", y=0.96)

    kpis = [
        ("Clean Customers", f"{tot:,}", "#1B365D"),
        ("Churned Customers", f"{churned:,}", "#B42318"),
        ("Overall Churn Rate", f"{rate:.2f}%", "#B42318"),
        ("Balance at Risk", f"${bal_risk / 1e6:.1f}M", "#1B365D"),
        ("Quarantined Rows", f"{q_cnt:,}", "#B54708"),
    ]
    for idx, (title, val, col) in enumerate(kpis):
        draw_kpi_card(fig.add_subplot(gs[0, idx]), title, val, col)

    ax1 = fig.add_subplot(gs[1, :2])
    ax1.set_facecolor("#FFFFFF")
    short_age = ["18-29", "30-44", "45-59", "60+"]
    b1 = ax1.bar(short_age, by_age["churn_rate_pct"],
                 color=["#2E7D32", "#4E89AE", "#B42318", "#EA580C"], width=0.52)
    ax1.set_title("Churn Rate % by Age Band", fontsize=11, fontweight="bold", color="#1B365D")
    ax1.set_ylabel("Churn Rate (%)")
    ax1.set_ylim(0, 50)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    for b in b1:
        ax1.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.0,
                 f"{b.get_height():.2f}%", ha="center", fontsize=8.5, fontweight="bold")

    ax2 = fig.add_subplot(gs[1, 2:])
    ax2.set_facecolor("#FFFFFF")
    b2 = ax2.barh(by_geo["geography"], by_geo["churn_rate_pct"],
                  color=["#4E89AE", "#2563EB", "#B42318"], height=0.5)
    ax2.set_title("Churn Rate % by Geography", fontsize=11, fontweight="bold", color="#1B365D")
    ax2.set_xlabel("Churn Rate (%)")
    ax2.set_xlim(0, 42)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    for b in b2:
        ax2.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2,
                 f"{b.get_width():.2f}%", va="center", fontsize=8.5, fontweight="bold")

    ax3 = fig.add_subplot(gs[2, :2])
    ax3.set_facecolor("#FFFFFF")
    b3 = ax3.bar([f"{int(p)} Prod" for p in by_prod["num_of_products"]], by_prod["churn_rate_pct"],
                 color=["#F59E0B", "#2E7D32", "#EA580C", "#B42318"], width=0.52)
    ax3.set_title("Churn Rate % by Product Count", fontsize=11, fontweight="bold", color="#1B365D")
    ax3.set_ylabel("Churn Rate (%)")
    ax3.set_ylim(0, 102)
    ax3.grid(axis="y", linestyle="--", alpha=0.4)
    for b in b3:
        ax3.text(b.get_x() + b.get_width() / 2, b.get_height() + 1.8,
                 f"{b.get_height():.2f}%", ha="center", fontsize=8.5, fontweight="bold")

    ax4 = fig.add_subplot(gs[2, 2:])
    ax4.set_facecolor("#FFFFFF")
    b4 = ax4.barh(by_act["active_status"], by_act["churn_rate_pct"],
                  color=["#0F766E", "#EA580C"], height=0.45)
    ax4.set_title("Churn Rate %: Active vs Inactive Members", fontsize=11, fontweight="bold", color="#1B365D")
    ax4.set_xlabel("Churn Rate (%)")
    ax4.set_xlim(0, 35)
    ax4.grid(axis="x", linestyle="--", alpha=0.4)
    for b in b4:
        ax4.text(b.get_width() + 0.6, b.get_y() + b.get_height() / 2,
                 f"{b.get_width():.2f}%", va="center", fontsize=9, fontweight="bold")

    fig.savefig("output/charts/page1_overview.png", dpi=180)
    plt.close(fig)

    # --- PAGE 2: SEGMENT DRILL-DOWN ---
    fig2 = plt.figure(figsize=(14, 7.5), facecolor="#F6F8FA")
    gs2 = gridspec.GridSpec(2, 2, hspace=0.42, wspace=0.42, left=0.13, right=0.96, top=0.88, bottom=0.09)
    fig2.suptitle("Segment Drill-Down: Geography × Age × Balance",
                  fontsize=15, fontweight="bold", color="#1B365D", y=0.95)

    ax_s1 = fig2.add_subplot(gs2[0, 0])
    pivot = df.pivot_table(index="age_band", columns="geography", values="exited", aggfunc="mean") * 100
    im = ax_s1.imshow(pivot.values, cmap="YlOrRd", aspect="auto", vmin=5, vmax=60)
    ax_s1.set_xticks(range(len(pivot.columns)))
    ax_s1.set_xticklabels(pivot.columns)
    ax_s1.set_yticks(range(len(pivot.index)))
    ax_s1.set_yticklabels(["18-29", "30-44", "45-59", "60+"])
    ax_s1.set_title("Churn Rate % Matrix: Age Band × Geography", fontsize=11, fontweight="bold", color="#1B365D")
    for i in range(len(pivot.index)):
        for j in range(len(pivot.columns)):
            val = pivot.iloc[i, j]
            ax_s1.text(j, i, f"{val:.1f}%", ha="center", va="center",
                       color="white" if val > 35 else "#111827", fontsize=9, fontweight="bold")
    fig2.colorbar(im, ax=ax_s1, fraction=0.046, pad=0.04)

    ax_s2 = fig2.add_subplot(gs2[0, 1])
    ax_s2.set_facecolor("#FFFFFF")
    bal_order = ["Zero Balance ($0)", "Low (<$75K)", "Medium ($75K-$130K)", "High ($130K+)"]
    bdf = by_bal.set_index("balance_segment").loc[bal_order].reset_index()
    b_bal = ax_s2.barh(bdf["balance_segment"], bdf["churn_rate_pct"],
                       color=["#64748B", "#2563EB", "#4E89AE", "#0F766E"], height=0.52)
    ax_s2.set_title("Churn Rate % by Balance Segment (Zero-Bal Flagged)", fontsize=11, fontweight="bold", color="#1B365D")
    ax_s2.set_xlabel("Churn Rate (%)")
    ax_s2.set_xlim(0, 38)
    ax_s2.grid(axis="x", linestyle="--", alpha=0.4)
    ax_s2.invert_yaxis()
    for b in b_bal:
        ax_s2.text(b.get_width() + 0.5, b.get_y() + b.get_height() / 2,
                   f"{b.get_width():.2f}%", va="center", fontsize=8.5, fontweight="bold")

    ax_s3 = fig2.add_subplot(gs2[1, 0])
    ax_s3.set_facecolor("#FFFFFF")
    b_geo2 = ax_s3.bar(by_geo["geography"], by_geo["total_balance_at_risk"] / 1e6,
                       color=["#4E89AE", "#2563EB", "#B42318"], width=0.45)
    ax_s3.set_title("Churned Balance at Risk by Geography ($M)", fontsize=11, fontweight="bold", color="#1B365D")
    ax_s3.set_ylabel("USD ($ Millions)")
    ax_s3.set_ylim(0, 115)
    ax_s3.grid(axis="y", linestyle="--", alpha=0.4)
    for b in b_geo2:
        ax_s3.text(b.get_x() + b.get_width() / 2, b.get_height() + 2,
                   f"${b.get_height():.1f}M", ha="center", fontsize=8.5, fontweight="bold")

    ax_s4 = fig2.add_subplot(gs2[1, 1])
    ax_s4.set_facecolor("#FFFFFF")
    by_gen = df.groupby("gender", as_index=False)["exited"].mean()
    by_gen["churn_rate_pct"] = by_gen["exited"] * 100
    b_gen = ax_s4.bar(by_gen["gender"], by_gen["churn_rate_pct"], color=["#DB2777", "#2563EB"], width=0.4)
    ax_s4.set_title("Churn Rate % by Gender", fontsize=11, fontweight="bold", color="#1B365D")
    ax_s4.set_ylabel("Churn Rate (%)")
    ax_s4.set_ylim(0, 34)
    ax_s4.grid(axis="y", linestyle="--", alpha=0.4)
    for b in b_gen:
        ax_s4.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.7,
                   f"{b.get_height():.2f}%", ha="center", fontsize=9, fontweight="bold")

    fig2.savefig("output/charts/page2_segment_drilldown.png", dpi=180)
    plt.close(fig2)

    # --- PAGE 3: DATA QUALITY & QUARANTINE AUDIT ---
    fig3 = plt.figure(figsize=(14, 7.2), facecolor="#F6F8FA")
    gs3 = gridspec.GridSpec(2, 2, height_ratios=[1.15, 1.55], hspace=0.42, wspace=0.52,
                            left=0.06, right=0.96, top=0.88, bottom=0.07)
    fig3.suptitle("Data Quality & Quarantine Audit",
                  fontsize=15, fontweight="bold", color="#1B365D", y=0.95)

    ax_q0 = fig3.add_subplot(gs3[0, 0])
    ax_q0.set_facecolor("#FFFFFF")
    ax_q0.set_xticks([])
    ax_q0.set_yticks([])
    summary_text = (
        "Data Cleaning & Validation Summary\n\n"
        "• Raw customer records loaded: 10,025\n"
        "• Duplicate customer_id rows removed: 25\n"
        "• Quarantined rows excluded: 92\n"
        "    - Missing Geography: 45\n"
        "    - Age Outliers (<18 or >95): 32\n"
        "    - Negative Balance: 15\n"
        "• Zero-balance customers retained & flagged: 3,613\n"
        "• Clean customers retained: 9,908 (11/11 checks PASS)"
    )
    ax_q0.text(0.05, 0.5, summary_text, va="center", ha="left", fontsize=9.3, color="#1F2328", linespacing=1.42)

    ax_q1 = fig3.add_subplot(gs3[0, 1])
    ax_q1.set_facecolor("#FFFFFF")
    qc = quarantined["issue_reason"].value_counts().sort_values()
    bq = ax_q1.barh(qc.index, qc.values, color="#D97706", height=0.5)
    ax_q1.set_title("Quarantined Records by Reason", fontsize=11, fontweight="bold", color="#1B365D")
    ax_q1.set_xlabel("Record Count")
    ax_q1.set_xlim(0, 56)
    ax_q1.grid(axis="x", linestyle="--", alpha=0.4)
    for b in bq:
        ax_q1.text(b.get_width() + 1, b.get_y() + b.get_height() / 2,
                   f"{int(b.get_width())}", va="center", fontsize=9, fontweight="bold")

    ax_q2 = fig3.add_subplot(gs3[1, :])
    ax_q2.axis("off")
    sample_q = quarantined.head(10).copy()
    sample_q["raw_geography"] = sample_q["raw_geography"].fillna("NULL").replace("", "EMPTY")
    sample_q["balance"] = sample_q["balance"].apply(lambda v: f"${v:,.0f}")
    col_widths = [0.14, 0.13, 0.10, 0.08, 0.13, 0.12, 0.09, 0.21]
    tbl = ax_q2.table(
        cellText=sample_q.values,
        colLabels=sample_q.columns,
        colWidths=col_widths,
        loc="center",
        cellLoc="center",
    )
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.0)
    tbl.scale(1, 1.35)
    for (row, _), cell in tbl.get_celld().items():
        if row == 0:
            cell.set_facecolor("#1B365D")
            cell.set_text_props(color="white", fontweight="bold")
        else:
            cell.set_facecolor("#FFFFFF" if row % 2 else "#F6F8FA")
    ax_q2.set_title("Sample Quarantined Customer Records (First 10 of 92)", fontsize=11, fontweight="bold", color="#1B365D", pad=8)

    fig3.savefig("output/charts/page3_data_quality.png", dpi=180)
    plt.close(fig3)
    print("Generated 3 Bank Churn preview charts in output/charts/")


if __name__ == "__main__":
    main()
