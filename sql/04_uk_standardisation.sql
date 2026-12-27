USE ami_uk_2026h1;

-- Keep both input labels. The added fields define the reporting categories.
CREATE OR REPLACE SQL SECURITY INVOKER VIEW v_uk_registration_clean AS
SELECT s.*,
       CASE WHEN make IN ('MERCEDES', 'MERCEDES-BENZ') THEN 'MERCEDES-BENZ'
            ELSE make END AS make_standardised,
       CASE WHEN make IN ('MERCEDES', 'MERCEDES-BENZ') AND generic_model LIKE 'MERCEDES %'
            THEN CONCAT('MERCEDES-BENZ ', SUBSTRING(generic_model, 10))
            ELSE generic_model END AS generic_model_standardised
FROM stg_uk_registration AS s;

SELECT make_standardised, COUNT(*) AS total_rows, SUM(registrations) AS total_registrations
FROM v_uk_registration_clean
WHERE make_standardised = 'MERCEDES-BENZ'
GROUP BY make_standardised;
