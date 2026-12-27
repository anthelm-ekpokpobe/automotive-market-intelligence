USE ami_uk_2026h1;
-- Start a trusted MySQL client in the repository root. Use an empty staging table.
-- The file contains no header. See documentation/Methodology.md for import options.
LOAD DATA LOCAL INFILE './build/uk_long_mysql.csv'
INTO TABLE stg_uk_registration CHARACTER SET utf8mb4
FIELDS TERMINATED BY ',' ENCLOSED BY '"' ESCAPED BY '"'
LINES TERMINATED BY '\n'
(source_row,quarter_start,body_type,make,generic_model,model,fuel,@registrations,value_status,raw_value)
SET registrations=NULLIF(@registrations,'');
SHOW WARNINGS LIMIT 30;
SELECT COUNT(*) AS loaded_rows FROM stg_uk_registration;
