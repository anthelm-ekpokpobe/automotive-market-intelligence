# ============================================================
# AUTOMOTIVE MARKET INTELLIGENCE
# Advanced Statistical and Competitive Analysis
# Author: Anthelm Ekpokpobe
# ============================================================

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
from _data import OUTPUTS as OUTPUT
from _data import PLOTS as VISUAL
from _data import load
from scipy.stats import pearsonr, spearmanr

# ============================================================
# 1-2. Load the fixed six-quarter extract.
df = load()

mercedes = df[df["make_standardised"] == "MERCEDES-BENZ"].copy()

# ============================================================
# 3. QUARTERLY STATISTICAL DATASET
# ============================================================

quarterly = pd.DataFrame(
    {
        "UK Registrations": df.groupby("quarter_start")["registrations"].sum(),
        "Mercedes-Benz Registrations": mercedes.groupby("quarter_start")["registrations"].sum(),
    }
).sort_index()

quarterly["Mercedes-Benz Market Share (%)"] = (
    quarterly["Mercedes-Benz Registrations"] / quarterly["UK Registrations"] * 100
)

quarterly["Other Manufacturers Registrations"] = (
    quarterly["UK Registrations"] - quarterly["Mercedes-Benz Registrations"]
)

quarterly["UK QoQ Growth (%)"] = quarterly["UK Registrations"].pct_change() * 100

quarterly["Mercedes-Benz QoQ Growth (%)"] = (
    quarterly["Mercedes-Benz Registrations"].pct_change() * 100
)

quarterly.to_csv(OUTPUT / "08_quarterly_statistical_dataset.csv")

# ============================================================
# 4. DESCRIPTIVE STATISTICS
# ============================================================

metrics = ["UK Registrations", "Mercedes-Benz Registrations", "Mercedes-Benz Market Share (%)"]

descriptive = quarterly[metrics].describe().T

descriptive["Variance"] = quarterly[metrics].var()

descriptive["Coefficient of Variation (%)"] = (
    quarterly[metrics].std() / quarterly[metrics].mean() * 100
)

descriptive = descriptive.round(4)

print("\nDESCRIPTIVE STATISTICS")
print("=" * 70)
print(descriptive.to_string())

descriptive.to_csv(OUTPUT / "09_descriptive_statistics.csv")

# ============================================================
# 5. CORRELATION ANALYSIS
# ============================================================

x = quarterly["Other Manufacturers Registrations"]

y = quarterly["Mercedes-Benz Registrations"]

pearson_r, pearson_p = pearsonr(x, y)

# Six quarterly ranks are descriptive. Omit the small-sample asymptotic p-value.
spearman_r = spearmanr(x, y).statistic

correlation = pd.DataFrame(
    {
        "Method": ["Pearson", "Spearman"],
        "Correlation Coefficient": [pearson_r, spearman_r],
        "P-Value": [pearson_p, np.nan],
        "Inference": ["Conventional two-sided test", "Descriptive only (six quarters)"],
        "Observations": [len(quarterly), len(quarterly)],
    }
).round(4)

print("\nCORRELATION ANALYSIS")
print("=" * 70)
print(correlation.to_string(index=False))

correlation.to_csv(OUTPUT / "10_correlation_analysis.csv", index=False)

# ============================================================
# 6. EXPLORATORY OLS REGRESSION
# ============================================================

X = sm.add_constant(x)

model = sm.OLS(y, X).fit()

print("\nEXPLORATORY OLS REGRESSION")
print("=" * 70)
ols_text = model.summary().as_text()
print(ols_text)

regression = pd.DataFrame(
    {
        "Metric": [
            "Observations",
            "Intercept",
            "Market Sensitivity Coefficient",
            "R-Squared",
            "Adjusted R-Squared",
            "Coefficient P-Value",
        ],
        "Result": [
            model.nobs,
            model.params.iloc[0],
            model.params.iloc[1],
            model.rsquared,
            model.rsquared_adj,
            model.pvalues.iloc[1],
        ],
    }
).round(6)

regression.to_csv(OUTPUT / "11_regression_results.csv", index=False)

with open(OUTPUT / "12_ols_regression_summary.txt", "w", encoding="utf-8") as file:
    file.write(ols_text)

# ============================================================
# 7. COMPETITIVE STABILITY ANALYSIS
# ============================================================

manufacturer_quarterly = df.pivot_table(
    index="quarter_start",
    columns="make_standardised",
    values="registrations",
    aggfunc="sum",
    fill_value=0,
).sort_index()

market_share = manufacturer_quarterly.div(manufacturer_quarterly.sum(axis=1), axis=0) * 100

h1_2026 = manufacturer_quarterly.loc["2026-01-01":"2026-06-30"].sum()

top_manufacturers = h1_2026.nlargest(15).index

stability = pd.DataFrame(
    {
        "Mean Quarterly Registrations": manufacturer_quarterly.mean(),
        "Registration Standard Deviation": manufacturer_quarterly.std(),
        "Mean Market Share (%)": market_share.mean(),
        "Market Share Volatility (pp)": market_share.std(),
    }
)

stability["Registration CV (%)"] = (
    stability["Registration Standard Deviation"] / stability["Mean Quarterly Registrations"] * 100
)

stability = stability.loc[top_manufacturers]

stability = stability.sort_values("Market Share Volatility (pp)").round(4)

print("\nCOMPETITIVE STABILITY ANALYSIS")
print("=" * 70)
print(stability.to_string())

stability.to_csv(OUTPUT / "13_competitive_stability_analysis.csv")

# ============================================================
# 8. VISUALISATION THEME
# ============================================================

NAVY = "#101C2C"
GOLD = "#D6B98C"
IVORY = "#F2F0EA"
MUTED = "#9CB4CC"
GREEN = "#79C7AE"

plt.rcParams.update(
    {
        "figure.facecolor": NAVY,
        "axes.facecolor": NAVY,
        "axes.edgecolor": MUTED,
        "axes.labelcolor": IVORY,
        "axes.titlecolor": IVORY,
        "axes.titleweight": "bold",
        "xtick.color": IVORY,
        "ytick.color": IVORY,
        "text.color": IVORY,
        "grid.color": MUTED,
        "grid.alpha": 0.15,
        "font.family": "DejaVu Sans",
    }
)


def finish_chart(fig, filename):
    fig.text(
        0.02,
        0.025,
        "Source: UK DfT / DVLA | VEH0160 | Q1 2025 - Q2 2026\n"
        "Independent analytics portfolio | Anthelm Ekpokpobe",
        fontsize=8,
        color=MUTED,
    )
    fig.tight_layout(rect=[0, 0.08, 1, 1])
    fig.savefig(VISUAL / filename, dpi=300, bbox_inches="tight", facecolor=NAVY)
    plt.close(fig)


# ============================================================
# 9. CHART 04 - MARKET SHARE STABILITY
# ============================================================

fig, ax = plt.subplots(figsize=(12, 7))

labels = quarterly.index.to_period("Q").astype(str)

shares = quarterly["Mercedes-Benz Market Share (%)"]

ax.plot(labels, shares, color=GOLD, marker="o", markersize=8, linewidth=2.5)

ax.axhline(shares.mean(), color=MUTED, linestyle="--", label=f"Mean: {shares.mean():.2f}%")

for i, value in enumerate(shares):
    ax.annotate(
        f"{value:.2f}%",
        (i, value),
        xytext=(0, -18 if value == shares.min() else 12),
        textcoords="offset points",
        ha="center",
        color=IVORY,
    )

ax.set_ylim(shares.min() - 0.3, shares.max() + 0.4)

ax.set_title("Mercedes-Benz Quarterly Market Share Stability", fontsize=18, loc="left", pad=20)

ax.set_ylabel("UK Market Share (%)")

ax.grid(axis="y")

ax.legend(facecolor=NAVY)

finish_chart(fig, "04_mercedes_market_share_stability.png")

# ============================================================
# 10. CHART 05 - MARKET SENSITIVITY
# ============================================================

fig, ax = plt.subplots(figsize=(12, 7))

ax.scatter(x, y, color=GOLD, s=110, zorder=3)

x_line = np.linspace(x.min(), x.max(), 100)

y_line = model.params.iloc[0] + model.params.iloc[1] * x_line

ax.plot(x_line, y_line, color=GREEN, linestyle="--", linewidth=2)

for date in quarterly.index:
    ax.annotate(
        str(date.to_period("Q")),
        (x.loc[date], y.loc[date]),
        xytext=(7, 8),
        textcoords="offset points",
        fontsize=9,
    )

ax.text(
    0.03,
    0.95,
    f"Pearson r: {pearson_r:.3f}\n"
    f"R-squared: {model.rsquared:.3f}\n"
    f"Observations: {len(quarterly)}\n"
    "Exploratory analysis only",
    transform=ax.transAxes,
    va="top",
    fontsize=10,
    color=IVORY,
)

ax.margins(x=0.12, y=0.13)

ax.set_title("Mercedes-Benz Registration Sensitivity", fontsize=18, loc="left", pad=20)

ax.set_xlabel("Other UK Manufacturers' Quarterly Registrations")

ax.set_ylabel("Mercedes-Benz Quarterly Registrations")

ax.grid()

finish_chart(fig, "05_market_sensitivity_regression.png")

# ============================================================
# 11. CHART 06 - COMPETITIVE VOLATILITY
# ============================================================

fig, ax = plt.subplots(figsize=(12, 8))

chart_data = stability.sort_values("Market Share Volatility (pp)", ascending=False)

colours = [GOLD if name == "MERCEDES-BENZ" else MUTED for name in chart_data.index]

bars = ax.barh(chart_data.index, chart_data["Market Share Volatility (pp)"], color=colours)

ax.bar_label(bars, fmt="%.2f", padding=5, color=IVORY)

ax.set_xlim(0, chart_data["Market Share Volatility (pp)"].max() * 1.2)

ax.set_title("Competitive Market Share Volatility", fontsize=18, loc="left", pad=20)

ax.set_xlabel("Quarterly Market Share Standard Deviation (pp)")

ax.grid(axis="x")

finish_chart(fig, "06_competitive_market_share_volatility.png")

# ============================================================
# 12. METHODOLOGICAL LIMITATIONS
# ============================================================

limitations = (
    "METHODOLOGICAL LIMITATIONS\n"
    "==========================\n\n"
    "1. The dataset contains only six quarterly observations.\n"
    "2. Regression and correlation are exploratory and do not "
    "establish causation.\n"
    "3. Seasonal effects cannot be reliably isolated with "
    "the available history.\n"
    "4. Regression excludes Mercedes-Benz registrations from "
    "the explanatory market variable to reduce mechanical "
    "part-whole correlation.\n"
    "5. Statistical significance should be interpreted "
    "cautiously because of the small sample size.\n"
    "6. Results should not be used as validated forecasts.\n"
    "7. Competitive volatility covers the 15 largest "
    "manufacturers by H1 2026 registrations.\n"
    "8. Spearman correlation is descriptive. The p-value is omitted.\n"
)

with open(OUTPUT / "14_statistical_methodology_limitations.txt", "w", encoding="utf-8") as file:
    file.write(limitations)

print("\n" + "=" * 70)
print("ADVANCED STATISTICAL ANALYSIS COMPLETED")
print("=" * 70)

print("\nAnalytical outputs saved to:")
print(OUTPUT)

print("\nVisualisations saved to:")
print(VISUAL)

print("\nSeven analytical files generated.")
print("Three high-resolution charts generated.")
