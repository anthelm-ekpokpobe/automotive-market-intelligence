"""UK battery-electric competition and Mercedes-Benz model families."""

import matplotlib.pyplot as plt
import pandas as pd
from _data import OUTPUTS as OUTPUT_DIR
from _data import PLOTS as VISUAL_DIR
from _data import load
from matplotlib.ticker import StrMethodFormatter

df = load()

# Inspect fuel classifications
print("=" * 65)
print("ORIGINAL FUEL CLASSIFICATIONS")
print("=" * 65)

fuel_summary = df.groupby("fuel", dropna=False)["registrations"].sum().sort_values(ascending=False)

print(fuel_summary.to_string())

print("\nTotal fuel categories:", df["fuel"].nunique())
print("Total registrations:", f"{df['registrations'].sum():,}")

print("=" * 65)
print("FUEL CLASSIFICATION INSPECTION COMPLETED")
print("=" * 65)


# ============================================================
# POWERTRAIN CLASSIFICATION
# ============================================================

fuel_mapping = {
    "Battery electric": "BEV",
    "Petrol": "Conventional ICE",
    "Diesel": "Conventional ICE",
    "Hybrid electric (petrol)": "Non-Plug-in Hybrid",
    "Hybrid electric (diesel)": "Non-Plug-in Hybrid",
    "Plug-in hybrid electric (petrol)": "Plug-in Hybrid",
    "Plug-in hybrid electric (diesel)": "Plug-in Hybrid",
    "Other fuel types": "Other",
    "Gas": "Other",
    "Fuel cell electric": "Other",
    "Range extended electric": "Other",
}

df["powertrain_category"] = df["fuel"].map(fuel_mapping)

# Validate classification completeness
unclassified = df["powertrain_category"].isna().sum()

if unclassified:
    raise ValueError("Unclassified fuel categories detected")

# Summarise powertrain registrations
powertrain_summary = (
    df.groupby("powertrain_category")["registrations"]
    .sum()
    .sort_values(ascending=False)
    .reset_index()
)

powertrain_summary.columns = ["Powertrain Category", "Registrations"]

powertrain_summary["Market Share (%)"] = (
    powertrain_summary["Registrations"] / df["registrations"].sum() * 100
).round(2)

# Validate registration totals
if powertrain_summary["Registrations"].sum() != df["registrations"].sum():
    raise ValueError("Registration reconciliation failed")

print("\n" + "=" * 65)
print("STANDARDISED POWERTRAIN CLASSIFICATION")
print("=" * 65)

print(powertrain_summary.to_string(index=False))

print("\nUnclassified records:", unclassified)
print("Registration reconciliation: PASS")

# Export classification summary
powertrain_summary.to_csv(OUTPUT_DIR / "15_powertrain_classification_summary.csv", index=False)

print("\nPOWERTRAIN CLASSIFICATION COMPLETED")
print("=" * 65)


# ============================================================
# H1 ELECTRIFICATION PERFORMANCE ANALYSIS
# ============================================================


def electrification_metrics(year):

    period = df[(df["quarter_start"].dt.year == year) & (df["quarter_start"].dt.month <= 6)]

    mercedes = period[period["make_standardised"].str.strip().str.upper() == "MERCEDES-BENZ"]

    uk_total = period["registrations"].sum()

    mercedes_total = mercedes["registrations"].sum()

    uk_bev = period.loc[period["powertrain_category"] == "BEV", "registrations"].sum()

    mercedes_bev = mercedes.loc[mercedes["powertrain_category"] == "BEV", "registrations"].sum()

    return {
        "UK Total Registrations": uk_total,
        "Mercedes-Benz Total Registrations": mercedes_total,
        "UK BEV Registrations": uk_bev,
        "Mercedes-Benz BEV Registrations": mercedes_bev,
        "UK BEV Adoption (%)": uk_bev / uk_total * 100,
        "Mercedes-Benz BEV Mix (%)": mercedes_bev / mercedes_total * 100,
        "Mercedes-Benz BEV Market Share (%)": mercedes_bev / uk_bev * 100,
    }


h1_2025 = electrification_metrics(2025)
h1_2026 = electrification_metrics(2026)

electrification = pd.DataFrame({"H1 2025": h1_2025, "H1 2026": h1_2026})

electrification["Absolute Change"] = electrification["H1 2026"] - electrification["H1 2025"]

uk_bev_growth = (h1_2026["UK BEV Registrations"] / h1_2025["UK BEV Registrations"] - 1) * 100

mercedes_bev_growth = (
    h1_2026["Mercedes-Benz BEV Registrations"] / h1_2025["Mercedes-Benz BEV Registrations"] - 1
) * 100

bev_growth_gap = mercedes_bev_growth - uk_bev_growth

bev_adoption_gap = h1_2026["Mercedes-Benz BEV Mix (%)"] - h1_2026["UK BEV Adoption (%)"]

strategic_metrics = pd.DataFrame(
    {
        "Metric": [
            "UK BEV YoY Growth (%)",
            "Mercedes-Benz BEV YoY Growth (%)",
            "BEV Growth Gap (pp)",
            "BEV Adoption Gap (pp)",
            "Mercedes-Benz BEV Market Share Change (pp)",
            "Mercedes-Benz BEV Mix Change (pp)",
            "UK BEV Adoption Change (pp)",
        ],
        "Result": [
            uk_bev_growth,
            mercedes_bev_growth,
            bev_growth_gap,
            bev_adoption_gap,
            electrification.loc["Mercedes-Benz BEV Market Share (%)", "Absolute Change"],
            electrification.loc["Mercedes-Benz BEV Mix (%)", "Absolute Change"],
            electrification.loc["UK BEV Adoption (%)", "Absolute Change"],
        ],
    }
)

print("\n" + "=" * 65)
print("H1 ELECTRIFICATION PERFORMANCE")
print("=" * 65)

print(electrification.round(2).to_string())

print("\n" + "=" * 65)
print("STRATEGIC ELECTRIFICATION METRICS")
print("=" * 65)

print(strategic_metrics.round(2).to_string(index=False))

# Export analytical results

electrification.round(4).to_csv(
    OUTPUT_DIR / "16_electrification_performance.csv", index_label="Metric"
)

strategic_metrics.round(4).to_csv(
    OUTPUT_DIR / "17_strategic_electrification_metrics.csv", index=False
)

print("\nELECTRIFICATION PERFORMANCE ANALYSIS COMPLETED")
print("=" * 65)


# ============================================================
# COMPETITIVE ELECTRIFICATION BENCHMARKING
# ============================================================

h1_data = df[
    (df["quarter_start"].dt.year.isin([2025, 2026])) & (df["quarter_start"].dt.month <= 6)
].copy()

h1_data["year"] = h1_data["quarter_start"].dt.year

manufacturer_totals = (
    h1_data.groupby(["make_standardised", "year"])["registrations"]
    .sum()
    .unstack(fill_value=0)
    .reindex(columns=[2025, 2026], fill_value=0)
)

manufacturer_bev = (
    h1_data[h1_data["powertrain_category"] == "BEV"]
    .groupby(["make_standardised", "year"])["registrations"]
    .sum()
    .unstack(fill_value=0)
    .reindex(index=manufacturer_totals.index, columns=[2025, 2026], fill_value=0)
)

benchmark = pd.DataFrame(index=manufacturer_totals.index)

benchmark["H1 2025 BEV Registrations"] = manufacturer_bev[2025]

benchmark["H1 2026 BEV Registrations"] = manufacturer_bev[2026]

benchmark["BEV YoY Growth (%)"] = (
    manufacturer_bev[2026] / manufacturer_bev[2025].replace(0, float("nan")) - 1
) * 100

benchmark["H1 2026 BEV Market Share (%)"] = (
    manufacturer_bev[2026] / manufacturer_bev[2026].sum()
) * 100

benchmark["H1 2026 BEV Adoption (%)"] = (
    manufacturer_bev[2026] / manufacturer_totals[2026].replace(0, float("nan"))
) * 100

benchmark["BEV Market Share Change (pp)"] = (
    manufacturer_bev[2026] / manufacturer_bev[2026].sum()
    - manufacturer_bev[2025] / manufacturer_bev[2025].sum()
) * 100

benchmark["Growth Gap vs UK BEV (pp)"] = benchmark["BEV YoY Growth (%)"] - uk_bev_growth

benchmark["BEV Market Rank"] = (
    benchmark["H1 2026 BEV Registrations"]
    .where(benchmark["H1 2026 BEV Registrations"] > 0)
    .rank(method="min", ascending=False)
    .astype("Int64")
)

benchmark = benchmark.sort_values("H1 2026 BEV Registrations", ascending=False)

print("\n" + "=" * 65)
print("COMPETITIVE ELECTRIFICATION BENCHMARKING")
print("=" * 65)

print(benchmark.head(15).round(2).to_string())

print("\nMERCEDES-BENZ COMPETITIVE BEV POSITION")
print("=" * 65)

print(benchmark.loc["MERCEDES-BENZ"].round(2).to_string())

benchmark.round(4).to_csv(OUTPUT_DIR / "18_competitive_electrification_benchmark.csv")

print("\nCOMPETITIVE ELECTRIFICATION ANALYSIS COMPLETED")
print("=" * 65)


# ============================================================
# MERCEDES-BENZ MODEL-LEVEL PRODUCT ANALYSIS
# ============================================================

mercedes_product = h1_data[h1_data["make_standardised"] == "MERCEDES-BENZ"].copy()

model_col = "generic_model_standardised"

model_totals = (
    mercedes_product.groupby([model_col, "year"], dropna=False)["registrations"]
    .sum()
    .unstack(fill_value=0)
    .reindex(columns=[2025, 2026], fill_value=0)
)

model_bev = (
    mercedes_product[mercedes_product["powertrain_category"] == "BEV"]
    .groupby([model_col, "year"], dropna=False)["registrations"]
    .sum()
    .unstack(fill_value=0)
    .reindex(index=model_totals.index, columns=[2025, 2026], fill_value=0)
)

product = pd.DataFrame(index=model_totals.index)

product["H1 2025 Registrations"] = model_totals[2025]

product["H1 2026 Registrations"] = model_totals[2026]

product["Absolute Registration Change"] = model_totals[2026] - model_totals[2025]

product["YoY Growth (%)"] = (
    model_totals[2026] / model_totals[2025].replace(0, float("nan")) - 1
) * 100

product["H1 2026 Portfolio Share (%)"] = (model_totals[2026] / model_totals[2026].sum()) * 100

product["H1 2026 BEV Registrations"] = model_bev[2026]

product["Model BEV Mix (%)"] = (model_bev[2026] / model_totals[2026].replace(0, float("nan"))) * 100

product["Contribution to Mercedes BEV (%)"] = (model_bev[2026] / model_bev[2026].sum()) * 100

product = product.sort_values("H1 2026 Registrations", ascending=False)

# Product portfolio concentration

top_3_share = product.head(3)["H1 2026 Portfolio Share (%)"].sum()

top_5_share = product.head(5)["H1 2026 Portfolio Share (%)"].sum()

product_hhi = (product["H1 2026 Portfolio Share (%)"] ** 2).sum()

print("\n" + "=" * 65)
print("MERCEDES-BENZ MODEL-LEVEL PRODUCT PERFORMANCE")
print("=" * 65)

print(product.head(15).round(2).to_string())

print("\nPRODUCT PORTFOLIO CONCENTRATION")
print("=" * 65)

print(f"Leading model: {product.index[0]}")
print(f"Top 3 model portfolio share: {top_3_share:.2f}%")
print(f"Top 5 model portfolio share: {top_5_share:.2f}%")
print(f"Product portfolio HHI: {product_hhi:.2f}")

# Model-level powertrain composition

model_powertrain = mercedes_product[mercedes_product["year"] == 2026].pivot_table(
    index=model_col,
    columns="powertrain_category",
    values="registrations",
    aggfunc="sum",
    fill_value=0,
)

model_powertrain["Total Registrations"] = model_powertrain.sum(axis=1)

model_powertrain = model_powertrain.sort_values("Total Registrations", ascending=False)

print("\nMODEL POWERTRAIN COMPOSITION")
print("=" * 65)

print(model_powertrain.head(10).to_string())

# Registration reconciliation

print("\nPRODUCT DATA RECONCILIATION")
print("=" * 65)

print("H1 2026 Mercedes registrations:", f"{product['H1 2026 Registrations'].sum():,}")

print("H1 2026 Mercedes BEV registrations:", f"{product['H1 2026 BEV Registrations'].sum():,}")

if (
    product["H1 2026 Registrations"].sum() != h1_2026["Mercedes-Benz Total Registrations"]
    or product["H1 2026 BEV Registrations"].sum() != h1_2026["Mercedes-Benz BEV Registrations"]
):
    raise ValueError("Model totals do not reconcile to the Mercedes-Benz benchmark")

# Export analytical outputs

product.round(4).to_csv(OUTPUT_DIR / "19_mercedes_model_performance.csv")

model_powertrain.to_csv(OUTPUT_DIR / "20_mercedes_model_powertrain.csv")

print("\nMODEL-LEVEL PRODUCT ANALYSIS COMPLETED")
print("=" * 65)


# ============================================================
# CHART 07 - COMPETITIVE BEV MARKET POSITION
# ============================================================

NAVY = "#101B2D"
GOLD = "#D4B896"
IVORY = "#F2EFE8"
MUTED = "#91ABC3"


plt.rcParams.update(
    {
        "figure.facecolor": NAVY,
        "axes.facecolor": NAVY,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": IVORY,
        "text.color": IVORY,
        "xtick.color": IVORY,
        "ytick.color": IVORY,
        "font.family": "DejaVu Sans",
    }
)

bev_chart = benchmark.head(10).copy()

if "MERCEDES-BENZ" not in bev_chart.index:
    bev_chart = pd.concat([bev_chart, benchmark.loc[["MERCEDES-BENZ"]]])

bev_chart = bev_chart.sort_values("H1 2026 BEV Registrations", ascending=True)

colours = [GOLD if name == "MERCEDES-BENZ" else MUTED for name in bev_chart.index]

fig, ax = plt.subplots(figsize=(12, 8))

bars = ax.barh(bev_chart.index, bev_chart["H1 2026 BEV Registrations"], color=colours)

ax.bar_label(bars, fmt="{:,.0f}", padding=5, color=IVORY, fontsize=10)

ax.set_xlim(0, bev_chart["H1 2026 BEV Registrations"].max() * 1.20)

ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))

ax.set_xlabel("BEV Registrations")

ax.set_title(
    "Competitive BEV Market Position | H1 2026", fontsize=17, fontweight="bold", loc="left", pad=25
)

ax.grid(axis="x", alpha=0.12)

ax.set_axisbelow(True)

fig.text(0.05, 0.055, "Top 10 BEV manufacturers plus Mercedes-Benz", fontsize=9, color=GOLD)

fig.text(0.05, 0.030, "Source: UK DfT / DVLA | VEH0160 | H1 2026", fontsize=8, color=MUTED)

fig.text(
    0.05, 0.012, "Independent analytics portfolio | Anthelm Ekpokpobe", fontsize=8, color=MUTED
)

fig.tight_layout(rect=[0, 0.09, 1, 1])

fig.savefig(
    VISUAL_DIR / "07_competitive_bev_market_position.png",
    dpi=300,
    bbox_inches="tight",
    facecolor=NAVY,
)

plt.close(fig)

print("\nCHART 07 GENERATED SUCCESSFULLY")


# ============================================================
# CHART 08 - MODEL AND POWERTRAIN COMPOSITION
# ============================================================

powertrain_colours = {
    "BEV": GOLD,
    "Non-Plug-in Hybrid": "#91ABC3",
    "Plug-in Hybrid": "#579D9B",
    "Conventional ICE": "#626F80",
    "Other": "#9386A6",
}

powertrain_order = ["BEV", "Non-Plug-in Hybrid", "Plug-in Hybrid", "Conventional ICE", "Other"]

model_chart = model_powertrain.head(10).copy()

model_chart = model_chart.sort_values("Total Registrations", ascending=True)

model_labels = model_chart.index.str.replace("MERCEDES-BENZ ", "", regex=False)

fig, ax = plt.subplots(figsize=(13, 8))

left = pd.Series(0, index=model_chart.index)

for category in powertrain_order:
    if category in model_chart.columns:
        values = model_chart[category]

        ax.barh(
            model_labels,
            values,
            left=left,
            color=powertrain_colours[category],
            label=category,
            height=0.65,
        )

        left = left + values

for i, total in enumerate(model_chart["Total Registrations"]):
    ax.text(total + 120, i, f"{total:,.0f}", va="center", color=IVORY, fontsize=10)

ax.set_xlim(0, model_chart["Total Registrations"].max() * 1.18)

ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))

ax.set_xlabel("Vehicle Registrations")

ax.set_title(
    "Mercedes-Benz Model & Powertrain Composition | H1 2026",
    fontsize=17,
    fontweight="bold",
    loc="left",
    pad=25,
)

ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.10), ncol=3, frameon=False, fontsize=9)

ax.grid(axis="x", alpha=0.12)
ax.set_axisbelow(True)

fig.text(0.05, 0.055, "Top 10 model families by total registrations", fontsize=9, color=GOLD)

fig.text(0.05, 0.030, "Source: UK DfT / DVLA | VEH0160 | H1 2026", fontsize=8, color=MUTED)

fig.text(
    0.05, 0.012, "Independent analytics portfolio | Anthelm Ekpokpobe", fontsize=8, color=MUTED
)

fig.tight_layout(rect=[0, 0.10, 1, 1])

fig.savefig(
    VISUAL_DIR / "08_model_powertrain_composition.png", dpi=300, bbox_inches="tight", facecolor=NAVY
)

plt.close(fig)

print("\nCHART 08 GENERATED SUCCESSFULLY")


# ============================================================
# CHART 09 - MERCEDES-BENZ BEV PORTFOLIO CONTRIBUTION
# ============================================================

bev_product = product[product["H1 2026 BEV Registrations"] > 0].copy()

bev_product = bev_product.sort_values("Contribution to Mercedes BEV (%)", ascending=False).head(10)

bev_product = bev_product.sort_values("Contribution to Mercedes BEV (%)", ascending=True)

bev_labels = bev_product.index.str.replace("MERCEDES-BENZ ", "", regex=False)

colours = [GOLD if name == "CLA CLASS" else MUTED for name in bev_labels]

fig, ax = plt.subplots(figsize=(12, 8))

bars = ax.barh(
    bev_labels, bev_product["Contribution to Mercedes BEV (%)"], color=colours, height=0.65
)

for bar, (_, row) in zip(bars, bev_product.iterrows()):
    share = row["Contribution to Mercedes BEV (%)"]
    registrations = row["H1 2026 BEV Registrations"]

    ax.text(
        share + 0.8,
        bar.get_y() + bar.get_height() / 2,
        f"{share:.2f}% | {registrations:,.0f}",
        va="center",
        fontsize=10,
        color=IVORY,
    )

ax.set_xlim(0, bev_product["Contribution to Mercedes BEV (%)"].max() * 1.35)

ax.xaxis.set_major_formatter(StrMethodFormatter("{x:.0f}%"))

ax.set_xlabel("Contribution to Mercedes-Benz BEV Registrations (%)")

ax.set_title(
    "Mercedes-Benz BEV Portfolio Contribution | H1 2026",
    fontsize=17,
    fontweight="bold",
    loc="left",
    pad=25,
)

ax.grid(axis="x", alpha=0.12)
ax.set_axisbelow(True)

fig.text(
    0.05,
    0.055,
    f"Model contribution to {h1_2026['Mercedes-Benz BEV Registrations']:,} Mercedes-Benz BEV registrations",
    fontsize=9,
    color=GOLD,
)

fig.text(0.05, 0.030, "Source: UK DfT / DVLA | VEH0160 | H1 2026", fontsize=8, color=MUTED)

fig.text(
    0.05, 0.012, "Independent analytics portfolio | Anthelm Ekpokpobe", fontsize=8, color=MUTED
)

fig.tight_layout(rect=[0, 0.09, 1, 1])

fig.savefig(
    VISUAL_DIR / "09_bev_portfolio_contribution.png", dpi=300, bbox_inches="tight", facecolor=NAVY
)

plt.close(fig)

print("\nCHART 09 GENERATED SUCCESSFULLY")


# CHART 10: QUARTERLY BEV ADOPTION

quarter_data = df.copy()

quarter_data["analysis_quarter"] = pd.PeriodIndex(
    quarter_data["quarter_start"].astype(str), freq="Q"
)

mercedes_data = quarter_data[quarter_data["make_standardised"] == "MERCEDES-BENZ"]

uk_total = quarter_data.groupby("analysis_quarter")["registrations"].sum()

uk_bev = (
    quarter_data[quarter_data["fuel"] == "Battery electric"]
    .groupby("analysis_quarter")["registrations"]
    .sum()
)

mb_total = mercedes_data.groupby("analysis_quarter")["registrations"].sum()

mb_bev = (
    mercedes_data[mercedes_data["fuel"] == "Battery electric"]
    .groupby("analysis_quarter")["registrations"]
    .sum()
)

uk_adoption = uk_bev.reindex(uk_total.index, fill_value=0) / uk_total * 100

mb_adoption = mb_bev.reindex(mb_total.index, fill_value=0) / mb_total * 100

fig, ax = plt.subplots(figsize=(12, 7))

quarters = uk_total.index.astype(str)

ax.plot(
    quarters,
    mb_adoption.reindex(uk_total.index),
    color=GOLD,
    marker="o",
    linewidth=2.8,
    markersize=7,
    label="Mercedes-Benz",
)

ax.plot(
    quarters,
    uk_adoption,
    color="#A6B2BF",
    marker="o",
    linewidth=2.3,
    markersize=6,
    label="UK Market",
)

for i, value in enumerate(mb_adoption.reindex(uk_total.index)):
    ax.annotate(
        f"{value:.2f}%",
        (i, value),
        xytext=(0, -20 if value <= uk_adoption.iloc[i] else 14),
        textcoords="offset points",
        ha="center",
        color=GOLD,
        fontsize=9,
    )

for i, value in enumerate(uk_adoption):
    ax.annotate(
        f"{value:.2f}%",
        (i, value),
        xytext=(0, 14 if value >= mb_adoption.iloc[i] else -20),
        textcoords="offset points",
        ha="center",
        color="#A6B2BF",
        fontsize=9,
    )

ax.set_title(
    "Mercedes-Benz vs UK Quarterly BEV Adoption", fontweight="bold", fontsize=19, loc="left", pad=20
)

ax.set_ylabel("BEV Adoption (%)")
ax.set_xlabel("Quarter")
ax.legend(loc="upper left")
ax.grid(axis="y", alpha=0.15)
ax.margins(y=0.20)

fig.text(
    0.08, 0.045, "Source: UK DfT / DVLA | VEH0160 | Q1 2025 - Q2 2026", fontsize=8, color=IVORY
)

fig.text(
    0.08, 0.025, "Independent analytics portfolio | Anthelm Ekpokpobe", fontsize=8, color=IVORY
)

fig.tight_layout(rect=[0, 0.08, 1, 1])

fig.savefig(VISUAL_DIR / "10_quarterly_bev_adoption.png", dpi=300, bbox_inches="tight")

plt.close(fig)

print("CHART 10 GENERATED SUCCESSFULLY")

# Preserve the six quarterly inputs behind the two BEV trend lines.
pd.DataFrame(
    {
        "UK BEV": uk_bev.reindex(uk_total.index, fill_value=0),
        "Mercedes-Benz BEV": mb_bev.reindex(uk_total.index, fill_value=0),
    }
).to_csv(OUTPUT_DIR / "21_quarterly_bev_counts.csv", index_label="Quarter")
