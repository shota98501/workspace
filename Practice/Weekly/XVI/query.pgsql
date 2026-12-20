select * from practice_bookings
limit 5;

--Return one row per booking month and hotel, showing booking count, cancelled count, booked value, cancelled value, cancellation rate, and value cancellation rate.

--Add the overall monthly value cancellation rate across all hotels and each hotel’s gap from it in percentage points.
WITH
  cte AS (
    SELECT
    hotel,
    date_trunc('month',booked_date)::date as booked_month,
    sum(booking_id) as total_booking,
    count(*) FILTER(where cancelled = 1) as total_cancelled,
    round(sum(nights * nightly_rate)) as booked_value
    FROM practice_bookings
    GROUP BY
    hotel,
    date_trunc('month',booked_date)::date
  )
SELECT
hotel,
booked_month,
total_booking,
total_cancelled,
booked_value,
round(
  total_cancelled::numeric / NULLIF(total_booking, 0) * 100,
  2
) as cancellation_rate
from cte
order by hotel,booked_month;
