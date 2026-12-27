# Data dictionary

Each row represents a source combination of body type, make, generic model, detailed model and fuel in one quarter. The measure is the sum of registration counts. Counting rows would count combinations, including those with zero registrations.

## Standardised export

| Field | Meaning |
|---|---|
| `source_row` | Record number in the dated source file, starting at 2 after the header |
| `quarter_start` | First day of the calendar quarter |
| `body_type` | Original category. The sample retains Cars |
| `make` | Original make label |
| `generic_model` | DfT model family |
| `model` | Detailed model description |
| `fuel` | Original fuel classification |
| `registrations` | Number of first UK registrations for that combination and quarter |
| `value_status` | Known, confidential, unavailable, not applicable or blank. The selected extract has only known counts |
| `raw_value` | Original text of the count cell, preserved for checking |
| `make_standardised` | MERCEDES and MERCEDES-BENZ combined as MERCEDES-BENZ. Other labels retained |
| `generic_model_standardised` | For the two Mercedes labels, a leading MERCEDES followed by a space becomes MERCEDES-BENZ followed by a space |

The staging key is `source_row` plus `quarter_start`. The natural key uses the five original descriptive fields plus the quarter. Standardisation deliberately combines source labels before aggregation.

## Fuel groups

| Report group | Source labels |
|---|---|
| BEV | Battery electric |
| Conventional ICE | Petrol, Diesel |
| Non-Plug-in Hybrid | Hybrid electric (petrol), Hybrid electric (diesel) |
| Plug-in Hybrid | Plug-in hybrid electric (petrol), Plug-in hybrid electric (diesel) |
| Other | Other fuel types, Gas, Fuel cell electric, Range extended electric |

## Metrics

| Measure | Definition |
|---|---|
| Market share | Make registrations divided by all UK car registrations in the same period |
| UK rank | One plus the number of standardised makes with a higher registration count. Ties share rank |
| Active makes | Standardised labels with positive registrations in the period, including grouped labels |
| Year-on-year growth | 100 × (current count − prior count) / prior count, matching quarters across years |
| Gap to premium peer leader | Mercedes-Benz count minus the highest registration count among the six selected peers |
| Premium peer growth gap | Mercedes-Benz growth minus growth in the pooled registrations of Audi, BMW, Lexus, Porsche, Tesla and Volvo, in percentage points |
| Growth contribution | Make registration change divided by total UK registration change, expressed as a percentage |
| Mercedes-Benz BEV market share | Mercedes-Benz BEVs divided by all UK BEVs |
| Mercedes-Benz BEV mix | Mercedes-Benz BEVs divided by all Mercedes-Benz car registrations |
| UK BEV adoption | UK BEVs divided by all UK car registrations. This measures the mix of first registrations |
| Model BEV mix | BEV registrations in a family divided by all registrations in that family |
| Model contribution to brand BEVs | BEV registrations in a family divided by all Mercedes-Benz BEV registrations |
| Share movement or growth gap | Difference between percentage rates, measured in percentage points (pp) |
| CR4 and CR8 | Combined shares of the largest four and eight makes in each period |
| HHI | Sum of squared percentage shares, on a 0–10,000 scale. Model HHI uses shares within Mercedes-Benz |
| Share volatility | Sample standard deviation of six quarterly shares, in percentage points |
| Registration CV | Sample standard deviation of quarterly counts divided by their mean, expressed as a percentage |

Blank model or make growth rates indicate an undefined comparison when prior registrations were zero. QoQ rates for the first quarter have no earlier quarter in scope. The Spearman p-value is intentionally omitted.

[Source file](../data/README.md) · [Return to overview](../README.md)
