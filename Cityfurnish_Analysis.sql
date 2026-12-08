-- Cityfurnish synthetic analytics assignment | DuckDB
-- A1: monthly new rental starts and successful cash collections.
WITH rm AS (
 SELECT date_trunc('month', CAST(start_date AS DATE)) AS month, COUNT(*) AS new_rentals
 FROM rentals GROUP BY 1
), pm AS (
 SELECT date_trunc('month', CAST(payment_date AS DATE)) AS month, SUM(amount) AS successful_collections
 FROM payments WHERE lower(status)='success' GROUP BY 1
), months AS (SELECT month FROM rm UNION SELECT month FROM pm)
SELECT strftime(m.month,'%Y-%m') AS month, coalesce(r.new_rentals,0) AS new_rentals,
       coalesce(p.successful_collections,0) AS successful_collections
FROM months m LEFT JOIN rm r USING(month) LEFT JOIN pm p USING(month)
ORDER BY m.month;

-- A2: denominator = all cohort customers; success requires >=1 rental and every recorded rental closed by signup + 3 calendar months.
WITH outcomes AS (
 SELECT c.customer_id, date_trunc('month',CAST(c.signup_date AS DATE)) AS cohort_month,
        COUNT(r.rental_id) AS rental_count,
        COUNT(r.rental_id) FILTER (WHERE lower(r.status)='closed' AND r.end_date IS NOT NULL
          AND CAST(r.end_date AS DATE)<=CAST(c.signup_date AS DATE)+INTERVAL '3 months') AS timely_closed
 FROM customers c LEFT JOIN rentals r USING(customer_id)
 GROUP BY 1,2
)
SELECT strftime(cohort_month,'%Y-%m') AS cohort_month, COUNT(*) AS cohort_customers,
       COUNT(*) FILTER (WHERE rental_count>0 AND rental_count=timely_closed) AS successful_customers,
       ROUND(100.0*COUNT(*) FILTER (WHERE rental_count>0 AND rental_count=timely_closed)/COUNT(*),2) AS cohort_rate_pct
FROM outcomes GROUP BY cohort_month ORDER BY cohort_month;

-- A3a: payment-attempt success rate by acquisition channel.
SELECT c.channel, COUNT(*) AS payment_attempts,
       COUNT(*) FILTER (WHERE lower(p.status)='success') AS successful_attempts,
       ROUND(100.0*COUNT(*) FILTER (WHERE lower(p.status)='success')/COUNT(*),2) AS success_rate_pct
FROM payments p JOIN rentals r USING(rental_id) JOIN customers c USING(customer_id)
GROUP BY c.channel ORDER BY success_rate_pct DESC;

-- A3b: average duration for closed rentals only.
SELECT c.channel, COUNT(*) AS closed_rentals,
       ROUND(AVG(date_diff('day',CAST(r.start_date AS DATE),CAST(r.end_date AS DATE))),2) AS avg_duration_days
FROM rentals r JOIN customers c USING(customer_id)
WHERE lower(r.status)='closed' AND r.end_date IS NOT NULL
GROUP BY c.channel ORDER BY avg_duration_days DESC;

-- B: payment quality checks.
SELECT payment_id, COUNT(*) AS row_count FROM payments GROUP BY payment_id HAVING COUNT(*)>1;
SELECT p.*,r.monthly_rent FROM payments p LEFT JOIN rentals r USING(rental_id)
WHERE r.rental_id IS NOT NULL AND p.amount<>r.monthly_rent;
SELECT p.* FROM payments p LEFT JOIN rentals r USING(rental_id) WHERE r.rental_id IS NULL;

-- C: payments after recorded rental end date; reconciliation flag only.
SELECT p.payment_id,p.rental_id,p.payment_date,p.amount,p.status AS payment_status,r.end_date,
       date_diff('day',CAST(r.end_date AS DATE),CAST(p.payment_date AS DATE)) AS days_after_end_date
FROM payments p JOIN rentals r USING(rental_id)
WHERE r.end_date IS NOT NULL AND CAST(p.payment_date AS DATE)>CAST(r.end_date AS DATE)
ORDER BY p.payment_date,p.rental_id;
