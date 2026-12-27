# Dashboard validation

**27 December 2026** · H1 2026 compared with H1 2025

All 15 displayed card readings reconciled to the registration counts. Pages 1 and 2 repeat the volume and share cards, giving **13 distinct measures**. The [results table](../outputs/22_dashboard_cards.csv) records each display position separately.

| Page | Recalculated values in dashboard order | Matched |
|---|---|---:|
| UK overview | 1,170,318 UK registrations · 51,833 Mercedes-Benz registrations · 4.43% share · 5.82% brand growth · 9.83% UK growth | 5/5 |
| Competition | 51,833 registrations · 4.43% share · 7th place · −13,125 registrations vs BMW · +0.61 pp vs peers | 5/5 |
| Electrification | 11,794 brand BEVs · 16.65% growth · 4.14% of UK BEVs · 22.75% brand mix · 24.34% UK mix | 5/5 |

## Three competitive checks

| Question | Calculation | Result |
|---|---|---:|
| Where did Mercedes-Benz rank? | Six make labels recorded more than 51,833 registrations. The denominator counts labels with positive registrations. | 7 of 146 |
| How far behind was the peer leader? | 51,833 minus BMW’s 64,958 registrations | −13,125 |
| Did Mercedes-Benz grow faster than its peers? | 100 × (51,833 / 48,983 − 208,109 / 197,814) | +0.61 pp |

The peer calculation pools BMW, Audi, Volvo, Tesla, Porsche and Lexus. It reproduces the exported reading using combined totals. It does not establish how every internal DAX expression is written.

The report uses “manufacturers” as shorthand. The denominator is 146 active standardised make labels, including the grouped label **OTHER BRITISH** with 197 registrations. Company ownership groups are outside this ranking.

## Supporting values

The [53 supporting checks](../outputs/23_dashboard_details.csv) cover additional displayed figures, including repeated values across visuals. A check passes when the calculated result and the export match at the displayed precision. Counts are exact integers. Growth, share and gaps use two decimals, with one decimal for the BEV trend labels.

| Page | Checks | Matched |
|---|---|---:|
| UK overview | Share change, UK growth gap and four quarterly growth labels | 6/6 |
| Competition | Active labels, eight registration totals, eight share changes and three growth rates | 20/20 |
| Electrification | Five gaps or changes, five make totals, five model totals and 12 quarterly mix readings | 27/27 |

Subtracting rounded rates can introduce a rounding discrepancy. UK BEV growth was 26.6042% and Mercedes-Benz BEV growth was 16.6452%. The calculation from counts gives a gap of −9.9589 pp, displayed as **−9.96 pp**.

## Source-to-report checks

1. Rebuilt the selected quarters from the department’s archived UK file. The 63,715 source rows contained 33,908 unique car keys. Six quarters produced 203,448 rows, including 175,963 known zeros. The selected cells contained no suppressed, unavailable or blank counts.
2. Loaded the headerless staging file into an isolated MySQL 8.4.7 instance. The review used server-side file input in an offline run. The Windows client’s LOCAL file transfer was outside the test. The import produced no warnings and no duplicate natural keys.
3. Compared all 203,448 rows and 12 fields in the rebuilt SQL view with a separate Python transformation. They matched. All six [archived SQL controls](../outputs/uk_control_sql.csv) agreed with the new totals and status counts.
4. Reran the four original Python analyses after changing file paths. All 20 original outputs matched by row key and value, allowing for run timestamps, line endings and floating-point precision. The later publication copy documents two changes to statistical reporting in the [research log](Research_Log_v4.md).
5. Recalculated the card and chart readings from the resulting tables. The comparison targets were transcribed from the exported Power BI report. The [original three checks](../outputs/04_power_bi_reconciliation.csv) cover all six quarters, a different reporting period.

| Quarter | UK cars | Mercedes-Benz cars | UK BEVs | Mercedes-Benz BEVs |
|---|---:|---:|---:|---:|
| 2025 Q1 | 592,857 | 27,899 | 120,266 | 6,156 |
| 2025 Q2 | 472,763 | 21,084 | 104,770 | 3,955 |
| 2025 Q3 | 548,676 | 25,865 | 124,284 | 6,375 |
| 2025 Q4 | 457,098 | 16,702 | 123,905 | 5,001 |
| 2026 Q1 | 631,451 | 29,370 | 137,720 | 6,327 |
| 2026 Q2 | 538,867 | 22,463 | 147,185 | 5,467 |

The six quarters total 3,241,712 UK registrations and 143,383 Mercedes-Benz registrations. Their ratio is 4.42%. H1 2026 alone gives 4.43%.

## Limits

The rerun used the published source and a new SQL export. The original local 12-column CSV and PBIX were outside the review archive. The author tested slicers and tooltips in Power BI. This review checks the exported H1 view and supporting figures only. It does not certify every filter state, individual DAX formula or refresh path.

[Source and reproduction steps](Methodology.md) · [Return to overview](../README.md)
