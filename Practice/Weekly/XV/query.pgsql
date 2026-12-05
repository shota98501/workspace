select * from practice.practice_renewals
limit 10;

--Return one row per renewal month and plan, containing account count, renewed account count, renewal rate, prior MRR, renewed MRR, and NRR.

--Add the overall monthly NRR across all plans and each plan’s gap from that overall rate in percentage points.

--Return one row per renewal month and plan
SELECT
plan,
date_trunc('month',renewal_date)::date as
month_start
from practice.practice_renewals;

--account count
SELECT
count(account_id) as total_acount
from practice.practice_renewals;

--renewed account count
SELECT
count(renewed) as renewed_account
from practice.practice_renewals
WHERE renewed = 1;

--renewed_rate
SELECT
round(
    count(renewed) *100.0
)as renewed_rate
from practice.practice_renewals
where renewed = 1;


WITH monthly_plan AS (
    SELECT
        DATE_TRUNC('month', renewal_date)::date AS renewal_month,
        plan,
        COUNT(*) AS account_count,
        COUNT(*) FILTER (
            WHERE renewed = 1
        ) AS renewed_account_count,
        SUM(prior_mrr) AS total_prior_mrr,
        SUM(renewed_mrr) AS total_renewed_mrr
    FROM practice.practice_renewals
    GROUP BY
        DATE_TRUNC('month', renewal_date)::date,
        plan
),
with_rates AS (
    SELECT
        *,
        100.0 * renewed_account_count
            / NULLIF(account_count, 0) AS renewal_rate_pct,

        100.0 * total_renewed_mrr
            / NULLIF(total_prior_mrr, 0) AS nrr_pct,

        100.0 * SUM(total_renewed_mrr) OVER (
            PARTITION BY renewal_month
        ) / NULLIF(
            SUM(total_prior_mrr) OVER (
                PARTITION BY renewal_month
            ),
            0
        ) AS overall_monthly_nrr_pct
    FROM monthly_plan
)
SELECT
    renewal_month,
    plan,
    account_count,
    renewed_account_count,
    ROUND(renewal_rate_pct, 2) AS renewal_rate_pct,
    total_prior_mrr,
    total_renewed_mrr,
    ROUND(nrr_pct, 2) AS nrr_pct,
    ROUND(overall_monthly_nrr_pct, 2) AS overall_monthly_nrr_pct,
    ROUND(
        nrr_pct - overall_monthly_nrr_pct,
        2
    ) AS nrr_gap_pp
FROM with_rates
ORDER BY renewal_month, plan;

