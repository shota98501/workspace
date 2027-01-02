--Return one row per month and warehouse, showing job count, total units, total picking hours, units per labor hour, wrong units, and unit error rate.
--Add the overall monthly units per labor hour across all warehouses and each warehouse’s difference from it.
with cte as (
    select
        warehouse,
        date_trunc('month',pick_date)::date as pick_month,
        count(*) as total_jobs,
        sum(units) as total_units,
        round(sum(pick_minutes)) / 60.0 as total_picking_hours,
        count(wrong_units) as total_wrong_units
    from practice.practice_picks
    GROUP BY 
        warehouse,
        date_trunc('month',pick_date)::date
),
cte_rate as (
SELECT
    *,
    total_units
        / NULLIF(total_picking_hours,0)
        as units_per_labor_hours,

    100.0 * total_wrong_units
        / NULLIF(total_units ,0) as unit_error_rate_pct,

    sum(total_units) over (
        PARTITION BY pick_month
        ) / NULLIF(
            sum(total_picking_hours) over(
                PARTITION BY pick_month
            ),
            0
        ) as overall_monthly_units_per_hour
from cte
)
SELECT
warehouse,
pick_month,
total_jobs,
total_units,
round(total_picking_hours,2) as total_picking_hours,
round(units_per_labor_hours,2) as units_per_labor_hours,
total_wrong_units,
round(unit_error_rate_pct,2) as unit_error_rate_pct,
round(
    overall_monthly_units_per_hour,2
) as
 overall_monthly_units_per_hour,
round(
    units_per_labor_hours - overall_monthly_units_per_hour,
    2
) as productivity_difference
from cte_rate
order by
warehouse,
pick_month;
