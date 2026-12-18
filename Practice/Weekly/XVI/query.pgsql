select * from practice_bookings
limit 5;


--Return one row per booking month and hotel, showing booking count, cancelled count, booked value, cancelled value, cancellation rate, and value cancellation rate.

--Add the overall monthly value cancellation rate across all hotels and each hotel’s gap from it in percentage points.

select 
date_trunc('month',booked_date)::date as booked_month,
hotel,
sum(booking_id) 
from practice_bookings
GROUP BY
booked_month,
hotel
;

SELECT 
count(*) FILTER(
    where cancelled = 1
) as total_cancelled
from practice_bookings;

SELECT 
count(*) FILTER(
    where cancelled = 0
) as total_booked
from practice_bookings;