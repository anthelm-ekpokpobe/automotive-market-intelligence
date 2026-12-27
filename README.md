# Mercedes-Benz in the UK car market

**Where did Mercedes-Benz lose ground despite registering more cars?**

Mercedes-Benz added **2,850 UK car registrations** in the first half of 2026. Its share fell from **4.60% to 4.43%** as the wider market grew faster. The gap widened in Q2, when UK registrations rose 13.98% year on year and Mercedes-Benz registrations rose 6.54%.

[Dashboard checks](documentation/Validation_Report.md) · [Methods and reproduction](documentation/Methodology.md) · [Data dictionary](documentation/Data_Dictionary.md) · [Analysis notes](documentation/Research_Log_v4.md)

![UK overview showing H1 2026 registration growth of 5.82% for Mercedes-Benz against 9.83% for the UK](visualisations/dashboards/01_UK_Market_Overview.png)

## Where the pressure came from

| Measure | H1 2025 | H1 2026 | Change |
|---|---:|---:|---:|
| UK first car registrations | 1,065,620 | 1,170,318 | +9.83% |
| Mercedes-Benz first car registrations | 48,983 | 51,833 | +5.82% |
| Mercedes-Benz share of UK car registrations | 4.60% | 4.43% | −0.17 pp |
| UK battery-electric car registrations | 225,036 | 284,905 | +26.60% |
| Mercedes-Benz battery-electric registrations | 10,111 | 11,794 | +16.65% |
| Mercedes-Benz share of UK battery-electric registrations | 4.49% | 4.14% | −0.35 pp |

Percentage-point changes use unrounded rates. Each half-year covers January to June. The trend charts cover all six quarters from Q1 2025 through Q2 2026.

### Competition

Mercedes-Benz ranked **seventh** in UK registrations and finished **13,125 registrations behind BMW**, the largest of the six selected peers. Mercedes-Benz grew 0.61 percentage points faster than those peers combined. Audi grew faster still at 11.10%.

The growth chart highlights Audi, Mercedes-Benz and BMW. The peer KPI uses the combined registrations of Audi, BMW, Lexus, Porsche, Tesla and Volvo. That distinction matters when interpreting the two comparisons.

![Competitive intelligence showing the UK top eight and the gap to the selected peer leader](visualisations/dashboards/02_Competitive_Intelligence.png)

[Compare all makes](outputs/05_manufacturer_performance.csv) · [View market concentration](outputs/06_market_concentration.csv)

### Electrification and model dependence

Battery-electric vehicles (BEVs) accounted for 22.75% of Mercedes-Benz registrations and 24.34% of UK registrations. The brand ranked **11th in BEV volume**. Its BEV growth trailed the market by **9.96 percentage points**.

The CLA Class accounted for **5,988 of 11,794 Mercedes-Benz BEVs**. Across all powertrains, the CLA Class gained 4,227 registrations while the rest of the Mercedes-Benz range lost 1,377 combined. That split explains why the headline gain of 2,850 warrants a closer look at the product mix.

![Electrification and product performance showing the top five BEV makes and Mercedes-Benz model families](visualisations/dashboards/03_Electrification_Product_Performance.png)

[BEV ranking](outputs/18_competitive_electrification_benchmark.csv) · [Model families](outputs/19_mercedes_model_performance.csv) · [Powertrain mix](outputs/20_mercedes_model_powertrain.csv)

## What I would investigate next

1. **Q2 performance.** Compare registrations by model and sales channel against order intake, delivery times and fleet timing. The UK growth gap widened from 1.24 percentage points in Q1 to 7.44 in Q2.
2. **BEV concentration.** Track the share of BEV registrations outside the CLA Class. Check order conversion and availability by model before changing inventory or promotional spending.

The registration data identify where to investigate. They cannot establish changes in customer preferences, pricing, supply constraints or profitability.

## How to check the work

I used MySQL to standardise the make and model labels, Power BI and DAX for the three report pages, Excel for cross-checks and Python for reconciliation, analysis and charting. The report and Python analysis use a common CSV export.

Run the following from the repository root with Python 3.12. This check works offline with the included summary tables and uses only the Python standard library.

```bash
python python/05_verify_dashboard.py
```

The expected result is **15 of 15 card readings** and **53 of 53 supporting readings** matching the exported report. The test compares fixed displayed values. It does not operate the live Power BI model.

[Card comparisons](outputs/22_dashboard_cards.csv) · [Supporting comparisons](outputs/23_dashboard_details.csv) · [Python charts](visualisations/) · [AI contribution](documentation/AI_Contribution.md)

## Source and scope

UK Department for Transport, vehicle licensing statistics, [df_VEH0160_UK](https://www.gov.uk/government/statistical-data-sets/vehicle-licensing-statistics-data-files), based on DVLA records. The sample covers cars first registered in the UK, including eligible used imports. First registrations do not measure sales transactions or vehicles manufactured.

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).

**Anthelm Ekpokpobe** · Independent portfolio project. No affiliation with or endorsement by Mercedes-Benz AG.
