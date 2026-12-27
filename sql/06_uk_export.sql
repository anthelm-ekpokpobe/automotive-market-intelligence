USE ami_uk_2026h1;
-- Export the complete result with column names, UTF-8 encoding and comma delimiters.
-- File name in the project's data folder is UK registration standardised.csv
SELECT source_row, quarter_start, body_type, make, generic_model, model, fuel,
       registrations, value_status, raw_value, make_standardised, generic_model_standardised
FROM v_uk_registration_clean
ORDER BY source_row, quarter_start;
