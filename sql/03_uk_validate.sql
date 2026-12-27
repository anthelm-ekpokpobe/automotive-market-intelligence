USE ami_uk_2026h1;

-- Verify period coverage and missingness against the independently prepared profile.
SELECT quarter_start, value_status, COUNT(*) AS cells, SUM(registrations) AS known_units
FROM stg_uk_registration
GROUP BY quarter_start, value_status
ORDER BY quarter_start, value_status;

SELECT body_type, COUNT(*) AS cells
FROM stg_uk_registration
GROUP BY body_type;

-- Both the natural key and the staging primary key must be unique before standardisation.
SELECT quarter_start, body_type, make, generic_model, model, fuel, COUNT(*) AS duplicates
FROM stg_uk_registration
GROUP BY quarter_start, body_type, make, generic_model, model, fuel
HAVING COUNT(*) > 1
LIMIT 100;

SELECT fuel, COUNT(*) AS cells, SUM(registrations) AS known_units
FROM stg_uk_registration
GROUP BY fuel
ORDER BY known_units DESC;

SELECT make, COUNT(*) AS cells, SUM(registrations) AS known_units
FROM stg_uk_registration
GROUP BY make
ORDER BY known_units DESC
LIMIT 30;

SELECT COUNT(*) AS inconsistent
FROM stg_uk_registration
WHERE (value_status = 'known') <> (registrations IS NOT NULL)
   OR (value_status = 'known' AND raw_value <> CAST(registrations AS CHAR));

-- Retain the original make for diagnosing source labels.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_uk_make_quarter AS
SELECT quarter_start, make, SUM(registrations) AS known_units,
       SUM(value_status = 'confidential') AS suppressed_cells,
       SUM(value_status IN ('blank', 'unavailable')) AS unresolved_cells,
       SUM(value_status = 'not_applicable') AS not_applicable_cells
FROM stg_uk_registration
GROUP BY quarter_start, make;

-- Compare the six rows to outputs/uk_control_sql.csv before using the clean view.
SELECT quarter_start, SUM(known_units) AS known_units,
       SUM(suppressed_cells) AS suppressed_cells, SUM(unresolved_cells) AS unresolved,
       SUM(not_applicable_cells) AS not_applicable
FROM v_uk_make_quarter
GROUP BY quarter_start
ORDER BY quarter_start;
