USE ami_uk_2026h1;
-- 01. Six-quarter registration trend
SELECT
    quarter_start,
    SUM(registrations) AS uk_market_registrations,

    SUM(CASE
        WHEN make_standardised = 'MERCEDES-BENZ'
        THEN registrations
        ELSE 0
    END) AS mercedes_registrations,

    ROUND(
        100.0 * SUM(CASE
            WHEN make_standardised = 'MERCEDES-BENZ'
            THEN registrations
            ELSE 0
        END) / NULLIF(SUM(registrations), 0),
        2
    ) AS mercedes_market_share_pct

FROM v_uk_registration_clean
GROUP BY quarter_start
ORDER BY quarter_start;

-- 02. Competitor Benchmarking

WITH market AS (
    SELECT
        quarter_start,
        SUM(registrations) AS market_total
    FROM v_uk_registration_clean
    GROUP BY quarter_start
),
brands AS (
    SELECT
        quarter_start,
        make_standardised,
        SUM(registrations) AS brand_total
    FROM v_uk_registration_clean
    GROUP BY
        quarter_start,
        make_standardised
)
SELECT
    b.quarter_start,
    b.make_standardised,
    b.brand_total AS registrations,
    ROUND(
        100.0 * b.brand_total /
        NULLIF(m.market_total, 0),
        2
    ) AS market_share_pct
FROM brands b
JOIN market m
    ON b.quarter_start = m.quarter_start
WHERE b.make_standardised IN (
    'MERCEDES-BENZ',
    'BMW',
    'AUDI',
    'TESLA',
    'LEXUS',
    'VOLVO',
    'PORSCHE'
)
ORDER BY
    b.quarter_start,
    registrations DESC;

-- 03. Quarterly year-on-year growth

WITH quarterly AS (
    SELECT
        quarter_start,
        SUM(registrations)
            AS market_registrations,
        SUM(
            CASE
            WHEN make_standardised =
                'MERCEDES-BENZ'
            THEN registrations
            ELSE 0
        END
        ) AS mercedes_registrations
        FROM v_uk_registration_clean
        GROUP BY quarter_start
    )
    SELECT
        c.quarter_start,
        p.mercedes_registrations
            AS mercedes_previous_year,
        c.mercedes_registrations
            AS mercedes_current_year,
        ROUND(
            100.0 *
            (c.mercedes_registrations -
            p.mercedes_registrations) /
            NULLIF(p.mercedes_registrations, 0),
            2
        ) AS mercedes_yoy_growth_pct,
        ROUND(
            100.0 *
            (c.market_registrations -
            p.market_registrations) /
            NULLIF(p.market_registrations, 0),
            2
        ) AS market_yoy_growth_pct
    FROM quarterly c
    JOIN quarterly p
        ON c.quarter_start =
            DATE_ADD(p.quarter_start, INTERVAL 1 YEAR)
    ORDER BY c.quarter_start;

-- 04. First-half performance comparison

WITH half_year AS (
    SELECT
        YEAR(quarter_start) AS report_year,
        SUM(registrations)
            AS market_registrations,
        SUM(
            CASE
                WHEN make_standardised =
                    'MERCEDES-BENZ'
                THEN registrations
                ELSE 0
            END
        ) AS mercedes_registrations
        FROM v_uk_registration_clean
        WHERE QUARTER(quarter_start) IN (1, 2)
        GROUP BY YEAR(quarter_start)
    )
    SELECT
        report_year,
        market_registrations,
        mercedes_registrations,
        ROUND(
            100.0 * mercedes_registrations /
            NULLIF(market_registrations, 0),
            2
        ) AS market_share_pct
    FROM half_year
    ORDER BY report_year;

-- 05. Fuel Classification Inspection

SELECT
    fuel,
    SUM(registrations) AS registrations
FROM v_uk_registration_clean
GROUP BY fuel
ORDER BY registrations DESC;

-- 06. MERCEDES-BENZ fuel mix

SELECT
    fuel,
    SUM(registrations) AS total_registrations
FROM v_uk_registration_clean
WHERE make_standardised = 'MERCEDES-BENZ'
GROUP BY fuel
ORDER BY total_registrations DESC;

-- 07. Quarterly BEV performance

SELECT
    quarter_start,
    SUM(registrations)
        AS total_mercedes_registrations,
    SUM(
        CASE
            WHEN UPPER(TRIM(fuel)) IN (
                'BATTERY ELECTRIC'
            )
            THEN registrations
            ELSE 0
        END
    ) AS mercedes_bev_registrations,
    ROUND(
        100.0 *
        SUM(
            CASE
                WHEN UPPER(TRIM(fuel)) IN (
                    'BATTERY ELECTRIC'
                )
                THEN registrations
                ELSE 0
            END
        ) / NULLIF(SUM(registrations), 0),
        2
    ) AS mercedes_bev_mix_pct
FROM v_uk_registration_clean
WHERE make_standardised = 'MERCEDES-BENZ'
GROUP BY quarter_start
ORDER BY quarter_start;

-- 08. UK BEV market share

SELECT
    quarter_start,
    SUM(registrations)
        AS uk_bev_registrations,
    SUM(
        CASE
            WHEN make_standardised =
                'MERCEDES-BENZ'
            THEN registrations
            ELSE 0
        END
    ) AS mercedes_bev_registrations,
    ROUND(
        100.0 *
        SUM(
            CASE
                WHEN make_standardised =
                    'MERCEDES-BENZ'
                THEN registrations
                ELSE 0
            END
        ) / NULLIF(SUM(registrations), 0),
        2
    ) AS mercedes_bev_market_share_pct
FROM v_uk_registration_clean
WHERE UPPER(TRIM(fuel)) IN (
    'BATTERY ELECTRIC'
)
GROUP BY quarter_start
ORDER BY quarter_start;

-- 09. Top 10 Mercedes-Benz model families across all six quarters

SELECT
    generic_model_standardised,
    SUM(registrations)
        AS total_registrations
    FROM v_uk_registration_clean
    WHERE make_standardised = 'MERCEDES-BENZ'
    GROUP BY generic_model_standardised
    HAVING SUM(registrations) > 0
    ORDER BY total_registrations DESC
    LIMIT 10;

-- 10. Model-level H1 Growth

WITH model_performance AS (
    SELECT
        generic_model_standardised,
        SUM(
            CASE
                WHEN YEAR(quarter_start) = 2025
                THEN registrations
                ELSE 0
            END
            ) AS h1_2025,
            SUM(
                CASE
                    WHEN YEAR(quarter_start) = 2026
                    THEN registrations
                    ELSE 0
                END
            ) AS h1_2026
        FROM v_uk_registration_clean
        WHERE make_standardised = 'MERCEDES-BENZ'
        AND QUARTER(quarter_start) IN (1, 2)
        GROUP BY generic_model_standardised
)
SELECT
    generic_model_standardised,
    h1_2025,
    h1_2026,
    h1_2026 - h1_2025
        AS registration_change,
    ROUND(
        100.0 * (h1_2026 - h1_2025) /
        NULLIF(h1_2025, 0),
        2
    ) AS yoy_growth_pct
FROM model_performance
WHERE h1_2025 > 0 OR h1_2026 > 0
ORDER BY h1_2026 DESC;
