--Return one row per booking month, carrier, and service
SELECT
st.service,
s.carrier,
date_trunc('Month',s.booked_date) as month
from practice.practice_service_targets st
join practice.practice_shipments s
on st.service = s.service;


--Shipment count,late shipment count,late rate,Average shipping cost
WITH
  cte1 AS (
    SELECT 
    sum(shipment_id) as total_shipment
    from practice.practice_shipments
  ),
  cte2 AS (
    SELECT 
    count(*) FILTER(
    WHERE shi.service in ('Standard','Express')
    and shi.actual_days > s.promised_days
    ) as late_shipment
    from practice.practice_shipments shi
    JOIN practice.practice_service_targets s
    on s.service = shi.service
  ),
  cte3 AS (
    SELECT
    (count (case WHEN shi.service in ('Standard','Express')
    and shi.actual_days > s.promised_days then 1 end ) * 100.0) /count(*) as late_rate
    from practice.practice_shipments shi
    join practice.practice_service_targets s
    on s.service = shi.service
  ),
  cte4 AS (
    SELECT
    avg(shipping_cost) as average_shipping_cost
    from practice.practice_shipments
  )
SELECT 
*
FROM cte1,cte2,cte3,cte4;


WITH carrier_summary AS (
    SELECT
        DATE_TRUNC('month', s.booked_date)::date AS booking_month,
        s.carrier,
        s.service,
        COUNT(*) AS shipment_count,
        COUNT(*) FILTER (
            WHERE s.actual_days > t.promised_days
        ) AS late_shipment_count,
        AVG(s.shipping_cost) AS average_shipping_cost
    FROM practice.practice_shipments AS s
    JOIN practice.practice_service_targets AS t
        ON s.service = t.service
    GROUP BY
        DATE_TRUNC('month', s.booked_date)::date,
        s.carrier,
        s.service
),
with_rates AS (
    SELECT
        *,
        100.0 * late_shipment_count
            / NULLIF(shipment_count, 0) AS late_rate_pct,
        100.0 * SUM(late_shipment_count) OVER (
            PARTITION BY booking_month, service
        ) / NULLIF(
            SUM(shipment_count) OVER (
                PARTITION BY booking_month, service
            ),
            0
        ) AS overall_late_rate_pct
    FROM carrier_summary
)
SELECT
    booking_month,
    carrier,
    service,
    shipment_count,
    late_shipment_count,
    ROUND(late_rate_pct, 2) AS late_rate_pct,
    ROUND(average_shipping_cost, 2) AS average_shipping_cost,
    ROUND(overall_late_rate_pct, 2) AS overall_late_rate_pct,
    ROUND(
        late_rate_pct - overall_late_rate_pct,
        2
    ) AS gap_pp
FROM with_rates
ORDER BY booking_month, service, gap_pp DESC, carrier;
