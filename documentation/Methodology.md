# Reproducing the UK registration analysis

The original workflow reshaped DfT quarterly columns, standardised labels in MySQL, then exported the cleaned view as CSV. Power BI imported that CSV. Excel and Python provided separate checks on the same underlying records.

The public copy offers a short check using the saved tables and a full rebuild from the published data. Run each command from the repository root. On Windows, use `py -3.12` in place of `python` if needed. Rebuilds write to `build/`, keeping the published evidence in `outputs/` intact.

## 1. Verify the saved tables offline

```bash
python python/05_verify_dashboard.py
```

Only the Python standard library is needed. The script uses the saved quarterly, make, BEV and model tables and the original SQL controls. It recalculates counts and rates, compares them with the manually transcribed display targets and writes the detailed results to `build/saved_checks/`. A mismatch returns a nonzero exit status. The expected checks are 15/15 and 53/53.

## 2. Rebuild from source

Start in a fresh copy. Follow the [data instructions](../data/README.md) to save the published CSV. Python 3.12.16 was used for the review. In a virtual environment, install the tested packages and run preparation.

```bash
python -m pip install -r requirements.txt
python python/00_prepare_uk.py
```

Preparation checks the source fingerprint, selects Cars and the six named quarters, and tests for duplicate source keys. It stops on an unknown or suppressed count. It writes three local files.

| File | Purpose |
|---|---|
| `build/uk_profile.json` | Source hash, record counts and totals for each quarter |
| `build/uk_long_mysql.csv` | Ten quoted fields, no header, UTF-8 and LF line endings |
| `build/uk_python.csv` | Twelve-column Python reconstruction for comparison or a database-free rebuild |

**To reproduce without MySQL**, proceed to step 4. Leave the optional SQL export out of `data/` for this route.

## 3. Reproduce the SQL workflow if desired

Use a trusted, isolated MySQL 8.4 installation. Run the scripts individually in numeric order. The fresh schema name is `ami_uk_2026h1`. Stop if it already exists or if any statement reports an error. The workflow does not require access to the author's original database.

| SQL script | Expected result |
|---|---|
| [01 Setup](../sql/01_uk_setup.sql) | An empty staging table |
| [02 Load](../sql/02_uk_load_corrected.sql) | 203,448 rows, zero warnings |
| [03 Validate](../sql/03_uk_validate.sql) | Six known quarter totals matching [the SQL control file](../outputs/uk_control_sql.csv), zero duplicate keys and zero inconsistencies |
| [04 Standardise](../sql/04_uk_standardisation.sql) | A reporting view with original and standardised names. Mercedes-Benz has 22,110 rows and 143,383 registrations |
| [05 Analyse](../sql/05_uk_commercial_analysis.sql) | Ten queries for quarterly, half-year, competitive, BEV and model results |
| [06 Export](../sql/06_uk_export.sql) | The complete ordered 12-column result, with no row limit |

The loader expects a client started in the repository root. Where the client uses a different working directory, set the staging file path to the full local path with forward slashes. Use LOCAL only if the trusted client and server already permit it. For the server-side variant, place the staging file in the instance’s authorised import directory, use that absolute path and replace `LOAD DATA LOCAL INFILE` with `LOAD DATA INFILE`. The review tested the server-side variant.

Export the final result including column names as comma-separated UTF-8 text to `data/UK registration standardised.csv`. Use a new project copy so there is no existing file to overwrite. The scripts prefer this file when present and otherwise use `build/uk_python.csv`. Each prints the path it actually read.

## 4. Recalculate the full analysis

```bash
python python/01_data_validation.py
python python/02_exploratory_data_analysis.py
python python/03_advanced_statistical_analysis.py
python python/04_electrification_product_analysis.py
python python/05_verify_dashboard.py --rebuilt
```

| Script | Generated evidence |
|---|---|
| 01 | Tables 01–04 for data quality, quarterly totals and three historical six-quarter controls |
| 02 | Tables 05–07 and charts 01–03 for competition and concentration |
| 03 | Tables and text 08–14 and charts 04–06 for the six-quarter exploratory analysis |
| 04 | Tables 15–21 and charts 07–10 for powertrain and product performance |
| 05 | Tables 22–23 for the half-year report checks |

Find the first 21 results in `build/outputs/`, the ten charts in `build/visualisations/` and the two verification files in `build/rebuilt_checks/`. Compare them with the [saved evidence](../outputs/). If a script fails, resolve the error before interpreting existing files in the build directory.

Statsmodels warns that the omnibus normality test requires at least eight observations. The analysis has six quarters and reports no omnibus result. The OLS summary includes a run timestamp. Make and model rows with equal counts may appear in a different order across library versions. Compare them using the relevant name as a key.

## Reporting decisions

- H1 compares Q1 plus Q2 across 2025 and 2026. The six-quarter series also includes Q3 and Q4 of 2025. The trends therefore have a longer time span than the selected headline cards.
- Only `Battery electric` enters the BEV numerator. Other fuel labels remain in the all-car denominator. The [data dictionary](Data_Dictionary.md) lists every group.
- The Power BI competition page shows the eight largest makes by H1 2026 registrations. Its share change chart covers those same eight makes. The Python charts use a wider set for context.
- Growth rates use the previous period as denominator. A zero base leaves the growth rate undefined. Aggregated shares are ratios of summed counts. Each percentage-point gap uses unrounded rates.
- A result can be consistent across tools and still reflect limitations in the common source. First UK registrations include certain previously used vehicles. This limits comparisons with manufacturer deliveries or retail transaction data.

[Validation report](Validation_Report.md) · [Return to overview](../README.md)
