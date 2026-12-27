# ==========================================================
# AUTOMOTIVE MARKET INTELLIGENCE
# Mercedes-Benz | UK Automotive Market
# Script 02: Exploratory Data Analysis
# Author: Anthelm Ekpokpobe
# ==========================================================

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from _data import OUTPUTS as OUTPUT_DIR
from _data import PLOTS as VISUAL_DIR
from _data import load

# ==========================================================
# 1-2. Load the fixed six-quarter extract.
df = load()

# Select equivalent reporting periods

h1_2025 = df[(df["quarter_start"] >= "2025-01-01") & (df["quarter_start"] < "2025-07-01")].copy()

h1_2026 = df[(df["quarter_start"] >= "2026-01-01") & (df["quarter_start"] < "2026-07-01")].copy()

uk_2025 = h1_2025["registrations"].sum()
uk_2026 = h1_2026["registrations"].sum()

# ==========================================================
# 3. MANUFACTURER PERFORMANCE
# ==========================================================

manufacturer_2025 = h1_2025.groupby("make_standardised")["registrations"].sum()

manufacturer_2026 = h1_2026.groupby("make_standardised")["registrations"].sum()

performance = pd.concat([manufacturer_2025, manufacturer_2026], axis=1).fillna(0)

performance.columns = ["H1 2025 Registrations", "H1 2026 Registrations"]

performance = performance.astype(int)

# Retain manufacturers active in either period

performance = performance[performance.sum(axis=1) > 0].copy()

performance["Registration Change"] = (
    performance["H1 2026 Registrations"] - performance["H1 2025 Registrations"]
)

performance["YoY Growth (%)"] = (
    performance["Registration Change"]
    / performance["H1 2025 Registrations"].replace(0, np.nan)
    * 100
)

performance["H1 2025 Market Share (%)"] = performance["H1 2025 Registrations"] / uk_2025 * 100

performance["H1 2026 Market Share (%)"] = performance["H1 2026 Registrations"] / uk_2026 * 100

performance["Market Share Change (pp)"] = (
    performance["H1 2026 Market Share (%)"] - performance["H1 2025 Market Share (%)"]
)

performance["Growth Contribution (%)"] = (
    performance["Registration Change"] / (uk_2026 - uk_2025) * 100
)

performance = performance.sort_values("H1 2026 Registrations", ascending=False)

performance.index.name = "Manufacturer"

performance.round(4).to_csv(OUTPUT_DIR / "05_manufacturer_performance.csv")

print("\nTOP 10 MANUFACTURERS")
print("=" * 65)
print(performance.head(10).round(2).to_string())

# ==========================================================
# 4. MARKET CONCENTRATION
# ==========================================================


def concentration_metrics(registrations):

    registrations = registrations[registrations > 0].sort_values(ascending=False)

    shares = registrations / registrations.sum() * 100

    return {
        "Active Manufacturers": len(registrations),
        "HHI": (shares**2).sum(),
        "CR4 (%)": shares.head(4).sum(),
        "CR8 (%)": shares.head(8).sum(),
    }


concentration = pd.DataFrame(
    {
        "H1 2025": concentration_metrics(manufacturer_2025),
        "H1 2026": concentration_metrics(manufacturer_2026),
    }
)

concentration["Change"] = concentration["H1 2026"] - concentration["H1 2025"]

concentration.round(4).to_csv(OUTPUT_DIR / "06_market_concentration.csv")

print("\nMARKET CONCENTRATION")
print("=" * 65)
print(concentration.round(2).to_string())

# ==========================================================
# 5. MERCEDES-BENZ COMMERCIAL PERFORMANCE
# ==========================================================

mb = performance.loc["MERCEDES-BENZ"]

uk_growth = (uk_2026 - uk_2025) / uk_2025 * 100

mb_growth = mb["YoY Growth (%)"]

mb_rank = (
    performance["H1 2026 Registrations"].rank(method="min", ascending=False).loc["MERCEDES-BENZ"]
)

summary = pd.DataFrame(
    {
        "Metric": [
            "UK Registrations H1 2025",
            "UK Registrations H1 2026",
            "UK YoY Growth (%)",
            "Mercedes-Benz Registrations H1 2025",
            "Mercedes-Benz Registrations H1 2026",
            "Mercedes-Benz YoY Growth (%)",
            "Mercedes-Benz Market Share H1 2025 (%)",
            "Mercedes-Benz Market Share H1 2026 (%)",
            "Mercedes-Benz Market Share Change (pp)",
            "Growth Gap vs UK Market (pp)",
            "Mercedes-Benz Growth Contribution (%)",
            "Mercedes-Benz UK Market Rank",
        ],
        "Result": [
            uk_2025,
            uk_2026,
            uk_growth,
            mb["H1 2025 Registrations"],
            mb["H1 2026 Registrations"],
            mb_growth,
            mb["H1 2025 Market Share (%)"],
            mb["H1 2026 Market Share (%)"],
            mb["Market Share Change (pp)"],
            mb_growth - uk_growth,
            mb["Growth Contribution (%)"],
            mb_rank,
        ],
    }
)

summary.round(4).to_csv(OUTPUT_DIR / "07_mercedes_commercial_summary.csv", index=False)

print("\nMERCEDES-BENZ COMMERCIAL SUMMARY")
print("=" * 65)
print(summary.round(2).to_string(index=False))

# ==========================================================
# 6. PROFESSIONAL VISUALISATION SETTINGS
# ==========================================================

BACKGROUND = "#101820"
PANEL = "#18242F"
GOLD = "#D4B77D"
IVORY = "#F4F1E8"
MUTED = "#A9B8C5"
GREEN = "#79C9A3"
RED = "#E49A9A"

plt.rcParams.update(
    {
        "figure.facecolor": BACKGROUND,
        "axes.facecolor": PANEL,
        "axes.labelcolor": IVORY,
        "axes.edgecolor": MUTED,
        "xtick.color": IVORY,
        "ytick.color": IVORY,
        "text.color": IVORY,
        "font.family": "DejaVu Sans",
        "font.size": 11,
        "axes.titleweight": "bold",
        "grid.color": MUTED,
        "grid.alpha": 0.15,
        "savefig.facecolor": BACKGROUND,
    }
)


def finish_chart(fig, ax, filename):

    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.text(
        0.03, 0.045, "Source: UK DfT / DVLA | VEH0160 | H1 2025 vs H1 2026", fontsize=9, color=MUTED
    )

    fig.text(
        0.03, 0.018, "Independent analytics portfolio | Anthelm Ekpokpobe", fontsize=9, color=MUTED
    )

    fig.tight_layout(rect=[0.02, 0.09, 0.98, 0.92])

    fig.savefig(VISUAL_DIR / filename, dpi=300, bbox_inches="tight")

    plt.close(fig)


# ==========================================================
# 7. CHART 01 — MARKET SHARE LEADERS
# ==========================================================

top10 = performance.head(10).sort_values("H1 2026 Market Share (%)")

colours = [GOLD if name == "MERCEDES-BENZ" else MUTED for name in top10.index]

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.barh(top10.index, top10["H1 2026 Market Share (%)"], color=colours)

ax.bar_label(bars, fmt="%.2f%%", padding=5, color=IVORY)

ax.set_xlim(0, top10["H1 2026 Market Share (%)"].max() * 1.2)

ax.set_xlabel("UK Market Share (%)")

ax.set_title("UK Automotive Market Share Leaders | H1 2026", fontsize=19, loc="left", pad=20)

ax.grid(axis="x")

finish_chart(fig, ax, "01_uk_market_share_leaders.png")

# ==========================================================
# 8. CHART 02 — COMPETITIVE SHARE MOVEMENT
# ==========================================================

share_change = performance.head(10).sort_values("Market Share Change (pp)")

colours = [
    GOLD if name == "MERCEDES-BENZ" else GREEN if value >= 0 else RED
    for name, value in share_change["Market Share Change (pp)"].items()
]

fig, ax = plt.subplots(figsize=(12, 7))

bars = ax.barh(share_change.index, share_change["Market Share Change (pp)"], color=colours)

ax.bar_label(bars, fmt="%+.2f", padding=5, color=IVORY)

limit = max(share_change["Market Share Change (pp)"].abs().max() * 1.3, 0.1)

ax.set_xlim(-limit, limit)

ax.axvline(0, color=IVORY, linewidth=0.8)

ax.set_xlabel("Market Share Change (Percentage Points)")

ax.set_title(
    "Competitive Market Share Movement | H1 2025 vs H1 2026", fontsize=19, loc="left", pad=20
)

ax.grid(axis="x")

finish_chart(fig, ax, "02_competitive_share_movement.png")

# ==========================================================
# 9. CHART 03 — GROWTH VS MARKET POSITION
# ==========================================================

scatter = performance.head(15).dropna(subset=["YoY Growth (%)"])

fig, ax = plt.subplots(figsize=(12, 8))

for name, row in scatter.iterrows():
    is_mercedes = name == "MERCEDES-BENZ"

    ax.scatter(
        row["H1 2026 Market Share (%)"],
        row["YoY Growth (%)"],
        s=160 if is_mercedes else 65,
        color=GOLD if is_mercedes else MUTED,
        alpha=0.95,
    )

    ax.annotate(
        name
        if name in ["MERCEDES-BENZ", "BMW", "AUDI", "VOLKSWAGEN", "BYD", "MG", "TOYOTA"]
        else "",
        (row["H1 2026 Market Share (%)"], row["YoY Growth (%)"]),
        xytext=(8, 30) if is_mercedes else (5, 6),
        textcoords="offset points",
        fontsize=11 if is_mercedes else 7,
        color=GOLD if is_mercedes else IVORY,
        fontweight="bold" if is_mercedes else "normal",
    )

ax.axhline(
    uk_growth,
    color=GREEN,
    linestyle="--",
    linewidth=1.3,
    label=f"UK Market Growth: {uk_growth:.2f}%",
)

ax.set_xlabel("H1 2026 Market Share (%)")
ax.set_ylabel("Year-on-Year Registration Growth (%)")

ax.set_title("Manufacturer Growth vs Market Position | H1 2026", fontsize=19, loc="left", pad=20)

ax.margins(x=0.18, y=0.15)

ax.legend(facecolor=PANEL, edgecolor=MUTED, labelcolor=IVORY)

ax.grid()

finish_chart(fig, ax, "03_growth_vs_market_position.png")

# ==========================================================
# 10. COMPLETION
# ==========================================================

print("\n" + "=" * 65)
print("EXPLORATORY DATA ANALYSIS COMPLETED")
print("=" * 65)

print("\nAnalytical tables saved to:")
print(OUTPUT_DIR)

print("\nVisualisations saved to:")
print(VISUAL_DIR)

print("\nThree analytical tables generated.")
print("Three high-resolution charts generated.")
print("=" * 65)
