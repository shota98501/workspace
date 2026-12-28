select * from practice.practice_picks
limit 5;

--Return one row per month and warehouse, showing job count, total units, total picking hours, units per labor hour, wrong units, and unit error rate.
--Add the overall monthly units per labor hour across all warehouses and each warehouse’s difference from it.


--per month and warehouse
SELECT
warehouse,
date_trunc('month',pick_date)::date as pick_month
from practice.practice_picks
LIMIT 5;

--job count
SELECT
count(order_id)
from practice.practice_picks
LIMIT 5;

--total units
SELECT
sum(units) as total_units
from practice.practice_picks;

--total picking hours
SELECT
round(sum(pick_minutes)) as total_picking_hours
from practice.practice_picks;


--units per labor hour(Total units ÷ total picking hours)
SELECT
round(sum(units) / count(*)) as units_per_labor
from practice.practice_picks;

--wrong units
SELECT
count(wrong_units) as total_wrong_units
FROM practice.practice_picks
WHERE wrong_units > 0;

--unit error rate
with cte as (
    select
        warehouse,
        date_trunc('month',pick_date)::date as pick_month,
        count(order_id),
        sum(units) as total_units,
        round(sum(pick_minutes)) as total_picking_hours,
        round(sum(units) / count(*)) as units_per_labor,
        count(wrong_units) as total_wrong_units
    from practice.practice_picks
    GROUP BY 
        warehouse,
        date_trunc('month',pick_date)::date as pick_month
),
cte_rate as (

)