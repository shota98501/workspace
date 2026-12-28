--Return one row per month and warehouse, showing job count, total units, total picking hours, units per labor hour, wrong units, and unit error rate.
--Add the overall monthly units per labor hour across all warehouses and each warehouse’s difference from it.
with cte as (
    select
        warehouse,
        date_trunc('month',pick_date)::date as pick_month,
        count(order_id) as total_jobs,
        sum(units) as total_units,
        round(sum(pick_minutes)) as total_picking_hours,
        round(sum(units) / count(*)) as units_per_labor,
        count(wrong_units) as total_wrong_units
    from practice.practice_picks
    GROUP BY 
        warehouse,
        date_trunc('month',pick_date)::date
),
cte_rate as (
SELECT
    *,
    100.0 * total_wrong_units
        / NULLIF(total_units ,0) as unit_error_rate,

    100.0 * sum(total_units) over (
            PARTITION BY pick_month
        ) / NULLIF(
            sum(units_per_labor) over(
                PARTITION BY pick_month
            ),
            0
        ) as overall_unit_per_labor_rate
from cte
)
SELECT
warehouse,
pick_month,
total_jobs,
total_units,
total_picking_hours,
units_per_labor,
total_wrong_units,
round(unit_error_rate,2) as unit_error_rate_pct,
round(overall_unit_per_labor_rate) as overall_unit_per_labor_rate_pct
from cte_rate
order by
warehouse,
pick_month;
