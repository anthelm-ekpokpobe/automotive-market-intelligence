# Research log, version 4

**Anthelm Ekpokpobe** · 27 December 2026 · UK first car registrations, Q1 2025 to Q2 2026

## Market performance

The [quarterly counts](../outputs/03_quarterly_market_validation.csv) total 3,241,712 UK registrations. Standardising MERCEDES (109,911) and MERCEDES-BENZ (33,472) gives 143,383. Using only the second source spelling would omit most of the brand’s volume.

In H1 2026, Mercedes-Benz added 2,850 registrations and accounted for 2.72% of the UK increase of 104,698. This contribution was below its starting market share of 4.60%. The brand ended the half at 4.43%.

| Comparable period | Mercedes-Benz growth | UK growth | Mercedes-Benz minus UK |
|---|---:|---:|---:|
| Q1 2026 vs Q1 2025 | 5.27% | 6.51% | −1.24 pp |
| Q2 2026 vs Q2 2025 | 6.54% | 13.98% | −7.44 pp |
| H1 2026 vs H1 2025 | 5.82% | 9.83% | −4.01 pp |

The brand’s growth accelerated in Q2. The wider market accelerated more sharply. A commercial review should start with the Q2 gap and compare model availability, orders and fleet deliveries over the same period.

## Competitive position

The six selected peer makes increased combined registrations from 197,814 to 208,109, up 5.20%. Mercedes-Benz grew 0.61 pp faster on the unrounded figures. BMW remained the largest peer with 64,958 registrations even as its volume fell 3.10%. Audi rose 11.10% to 61,184. BYD, outside the selected peer group, increased registrations from 19,394 to 37,773 and gained 1.41 pp of UK share.

| Concentration measure | H1 2025 | H1 2026 |
|---|---:|---:|
| Active standardised make labels | 137 | 146 |
| HHI | 441.73 | 391.61 |
| Combined top four share | 26.99% | 24.26% |
| Combined top eight share | 46.52% | 42.61% |

All three [concentration measures](../outputs/06_market_concentration.csv) declined. The leading makes held a smaller share of registrations. The figures alone cannot identify customer switching between brands.

## Electrification and product performance

Mercedes-Benz BEV registrations grew from 10,111 to 11,794. The UK BEV total grew from 225,036 to 284,905. The brand’s internal BEV mix rose 2.11 pp to 22.75%, while its share of UK BEV registrations fell 0.35 pp to 4.14%. The denominators explain how both statements can hold at once.

Tesla led UK BEV registrations with 27,734. Mercedes-Benz ranked 11th in BEVs versus seventh across all powertrains. The [benchmark](../outputs/18_competitive_electrification_benchmark.csv) shows the full comparison.

| Mercedes-Benz model measure | H1 2026 result |
|---|---:|
| CLA Class registrations across all powertrains | 11,229 |
| CLA Class battery-electric registrations | 5,988 |
| Share of CLA Class registrations that were BEVs | 53.33% |
| Share of Mercedes-Benz BEVs from the CLA Class | 50.77% |
| Top three model families’ share of brand registrations | 47.55% |
| Top five model families’ share | 63.33% |
| Model-family HHI within Mercedes-Benz | 1,054.69 |

Excluding the CLA Class, registrations fell from 41,981 to 40,604 (−3.28%). These figures support monitoring product concentration. They do not show whether CLA customers switched from other models or why other families declined.

## Statistical evidence and limits

The [six quarters](../outputs/08_quarterly_statistical_dataset.csv) average 540,285 UK registrations and 23,897 Mercedes-Benz registrations. The unweighted mean quarterly brand share is 4.39%, compared with a registration-weighted share of 4.42%. The sample standard deviation is 0.4168 pp. Mercedes-Benz showed the sixth-lowest share volatility among the [15 largest H1 2026 makes](../outputs/13_competitive_stability_analysis.csv). A stable share can accompany slow growth.

The fitted model regresses Mercedes-Benz quarterly registrations on UK registrations excluding Mercedes-Benz. The exclusion reduces mechanical correlation from including the brand in both variables. Pearson r is 0.9474, Spearman ρ is 1.0000 and in-sample R² is 0.8975 (adjusted 0.8719). With only six observations and four residual degrees of freedom, the conventional slope p-value of 0.0041 requires caution. The fit describes this sample only. Seasonality, serial dependence and causality remain unresolved.

The omnibus normality test requires more observations. The large condition number in the [OLS summary](../outputs/12_ols_regression_summary.txt) may reflect the scale of the predictor and intercept. The single-predictor fit does not support a multicollinearity diagnosis solely from that number. No forecasts were made.

## Reproducibility review

The original 20 analytical files were reproduced before refining the publication copy. The correlation table (10) now leaves the small-sample Spearman p-value blank instead of displaying a misleading 0.0. The limitations note (14) explains why. The coefficient and all business KPIs are unchanged.

The portable scripts use relative paths, check input structure, validate registration totals and save reruns separately. The published tables add quarterly BEV counts (21), individual dashboard card checks (22) and supporting checks (23). For the technical scope, see the [validation report](Validation_Report.md).

[Source](../data/README.md) · [AI assistance](AI_Contribution.md) · [Return to overview](../README.md)
