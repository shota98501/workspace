select * from practice.practice_service_targets;

select * FROM practice.practice_shipments
LIMIT 10;

--Return one row per booking month, carrier, and service,
SELECT
st.service,
s.carrier,
date_trunc('Month',s.booked_date) as month
from practice.practice_service_targets st
join practice.practice_shipments s
on st.service = s.service;

--showing shipment count, 
SELECT 
shipment_id
from practice.practice_shipments;

--late shipment count, 
SELECT 
count(*) FILTER(
    WHERE shi.service in ('Standard','Express')
    and shi.actual_days > s.promised_days
) as late_shipment
from practice.practice_shipments shi
JOIN practice.practice_service_targets s
on s.service = shi.service;

--late rate, 
SELECT
(count (case WHEN shi.service in ('Standard','Express')
    and shi.actual_days > s.promised_days then 1 end ) * 100.0) /count(*) as late_rate
from practice.practice_shipments shi
join practice.practice_service_targets s
on s.service = shi.service;

--and average shipping cost.
SELECT
avg(shipping_cost) as average_shipping_cost
from practice.practice_shipments;
