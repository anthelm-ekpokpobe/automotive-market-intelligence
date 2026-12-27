-- MySQL 8.0.16 or newer. Use a fresh schema. Stop if the database exists.
CREATE DATABASE ami_uk_2026h1 CHARACTER SET utf8mb4 COLLATE utf8mb4_bin;
USE ami_uk_2026h1;
CREATE TABLE IF NOT EXISTS stg_uk_registration (
 source_row INT UNSIGNED NOT NULL, quarter_start DATE NOT NULL,
 body_type VARCHAR(40) NOT NULL, make VARCHAR(120) NOT NULL,
 generic_model VARCHAR(120) NOT NULL, model VARCHAR(160) NOT NULL,
 fuel VARCHAR(80) NOT NULL, registrations BIGINT UNSIGNED NULL,
 value_status VARCHAR(20) NOT NULL, raw_value VARCHAR(40) NOT NULL,
 PRIMARY KEY (source_row,quarter_start),
 CHECK (value_status IN ('known','confidential','unavailable','not_applicable','blank')),
 CHECK ((value_status='known' AND registrations IS NOT NULL) OR (value_status<>'known' AND registrations IS NULL))
) ENGINE=InnoDB;
SELECT COUNT(*) AS must_be_zero_before_load FROM stg_uk_registration;
-- STOP if nonzero. For a new vintage, use a new staging table/database, not an append.
