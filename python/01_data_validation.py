# ==========================================================
# AUTOMOTIVE MARKET INTELLIGENCE
# Mercedes-Benz | UK Automotive Market
# Script 01: Data Quality and Registration Validation
# Author: Anthelm Ekpokpobe
# ==========================================================

import pandas as pd
from _data import OUTPUTS as OUTPUT_DIR
from _data import load

# 1-2. Read and validate the fixed source extract.
df = load()

print("\nDATASET OVERVIEW")
print("=" * 60)
print("Rows:", f"{len(df):,}")
print("Columns:", len(df.columns))
df.info()

# 3. Data quality assessment

quality = {
    "Total records": len(df),
    "Total columns": len(df.columns),
    "Missing values": int(df.isna().sum().sum()),
    "Duplicate records": int(df.duplicated().sum()),
    "Negative registrations": int((df["registrations"] < 0).sum()),
    "Zero registrations": int((df["registrations"] == 0).sum()),
    "Quarters covered": df["quarter_start"].nunique(),
}

quality_report = pd.DataFrame(quality.items(), columns=["Metric", "Result"])

print("\nDATA QUALITY REPORT")
print("=" * 60)
print(quality_report.to_string(index=False))

quality_report.to_csv(OUTPUT_DIR / "01_data_quality_report.csv", index=False)

# 4. Missing values by column

missing_report = df.isna().sum().reset_index()

missing_report.columns = ["Column", "Missing Values"]

missing_report.to_csv(OUTPUT_DIR / "02_missing_values_report.csv", index=False)

# 5. Mercedes-Benz dataset

mercedes = df[df["make_standardised"] == "MERCEDES-BENZ"].copy()

# 6. Overall market reconciliation

uk_total = df["registrations"].sum()

mercedes_total = mercedes["registrations"].sum()

market_share = mercedes_total / uk_total * 100

print("\nMARKET RECONCILIATION")
print("=" * 60)
print(f"UK registrations: {uk_total:,}")
print(f"Mercedes-Benz registrations: {mercedes_total:,}")
print(f"Mercedes-Benz market share: {market_share:.2f}%")

# 7. Quarterly registration analysis

quarterly = pd.DataFrame(
    {
        "UK Registrations": df.groupby("quarter_start")["registrations"].sum(),
        "Mercedes-Benz Registrations": mercedes.groupby("quarter_start")["registrations"].sum(),
    }
)

quarterly["Mercedes-Benz Market Share (%)"] = (
    quarterly["Mercedes-Benz Registrations"] / quarterly["UK Registrations"] * 100
)

quarterly = quarterly.round(4)

print("\nQUARTERLY MARKET PERFORMANCE")
print("=" * 60)
print(quarterly.to_string())

quarterly.to_csv(OUTPUT_DIR / "03_quarterly_market_validation.csv")

# 8. Six-quarter controls transcribed during the first report review.
# These constants are comparison targets only. Script 05 checks the H1 cards.

reconciliation = pd.DataFrame(
    {
        "Metric": [
            "UK Registrations",
            "Mercedes-Benz Registrations",
            "Mercedes-Benz Market Share (%)",
        ],
        "Python Result": [uk_total, mercedes_total, round(market_share, 2)],
        "Power BI Result": [3241712, 143383, 4.42],
    }
)

reconciliation["Difference"] = (
    reconciliation["Python Result"] - reconciliation["Power BI Result"]
).round(4)

reconciliation["Status"] = (reconciliation["Difference"].abs() < 0.0001).map(
    {True: "PASS", False: "REVIEW"}
)

print("\nPOWER BI RECONCILIATION")
print("=" * 60)
print(reconciliation.to_string(index=False))

reconciliation.to_csv(OUTPUT_DIR / "04_power_bi_reconciliation.csv", index=False)

print("\n" + "=" * 60)
print("DATA VALIDATION COMPLETED")
print("Results saved to:")
print(OUTPUT_DIR)
print("=" * 60)
if not reconciliation["Status"].eq("PASS").all():
    raise ValueError("The six-quarter totals require review.")
