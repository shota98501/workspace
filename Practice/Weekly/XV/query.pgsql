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



