--Return one row per month and production line, containing batch count, planned units, defective units, defect rate, production cost, scrap cost, and scrap cost rate.
--Add the overall monthly scrap cost rate across all lines and each line’s gap from that rate in percentage points.
with monthly_line as(
    SELECT
        date_trunc('month', production_date)::date as production_month,
        line,
        count(batch_id) as total_batches,
        sum(planned_units) as total_planned_units,
        sum(defective_units) as total_defective_units,
        round(sum(planned_units) * sum(unit_cost)) as production_cost,
        round(sum(defective_units) * sum(unit_cost)) as scrap_cost
    from practice.practice_batches
    GROUP BY
        date_trunc('month', production_date)::date,
        line
),
with_rates as (
    SELECT
        *,
        100.0 * total_defective_units
            / NULLIF(total_planned_units, 0)as defect_rate_pct,

        100.0 * scrap_cost 
            / NULLIF(production_cost,0) as scrap_cost_rate_pct,
    
        100.0 * sum(scrap_cost) over (
            PARTITION BY production_month
        ) / NULLIF(
            sum(production_cost) over(
                PARTITION BY production_month
            ),
            0
        ) as overall_monthly_scrap_rate_pct
    from monthly_line
)
SELECT
production_month,
line,
total_batches,
total_planned_units,
total_defective_units,
round(defect_rate_pct,2) as defect_rate_pct,
production_cost,
scrap_cost,
round(scrap_cost_rate_pct,2) as scrap_cost_rate_pct,
round(
    overall_monthly_scrap_rate_pct,2
) as overall_monthly_scrap_rate_pct,
round(
    scrap_cost_rate_pct - overall_monthly_scrap_rate_pct,
    2
) as scrap_rate_gap_pp
from with_rates
order BY
production_month,line;