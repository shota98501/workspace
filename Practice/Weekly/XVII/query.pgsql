SELECT * from practice.practice_batches
limit 5;


--Return one row per month and production line, containing batch count, planned units, defective units, defect rate, production cost, scrap cost, and scrap cost rate.

--Add the overall monthly scrap cost rate across all lines and each line’s gap from that rate in percentage points.

--one row per month and production line,
SELECT
line,
date_trunc('month', production_date)::date as per_month
from practice.practice_batches;

--batch count
SELECT
count(batch_id) as total_batch
from practice.practice_batches
LIMIT 5;