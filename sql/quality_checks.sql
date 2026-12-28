-- SQL data-quality checks (SQLite dialect; portable to SQL Server / Snowflake
-- with minor date-function changes). Each check returns failing claim_ids.

-- 1. Duplicate claim_ids
SELECT claim_id, COUNT(*) AS occurrences
FROM claims GROUP BY claim_id HAVING COUNT(*) > 1;

-- 2. Null critical fields
SELECT claim_id FROM claims
WHERE member_id IS NULL OR provider_id IS NULL
   OR service_date IS NULL OR procedure_code IS NULL;

-- 3. Orphan member / provider keys (referential integrity)
SELECT c.claim_id FROM claims c
LEFT JOIN members m   ON c.member_id   = m.member_id
LEFT JOIN providers p ON c.provider_id = p.provider_id
WHERE m.member_id IS NULL OR p.provider_id IS NULL;

-- 4. Invalid amounts: negative paid, allowed greater than billed, paid > allowed
SELECT claim_id FROM claims
WHERE paid_amount < 0 OR allowed_amount > billed_amount OR paid_amount > allowed_amount;

-- 5. Invalid dates: paid before service, future service date
SELECT claim_id FROM claims
WHERE paid_date < service_date OR service_date > DATE('2026-12-31');

-- 6. Invalid diagnosis codes (not in reference list)
SELECT claim_id FROM claims
WHERE diagnosis_code NOT IN ('E11.9','I10','J45.909','M54.5','Z00.00','E78.5','F32.9','K21.9');

-- 7. Reconciliation: billed vs allowed vs paid totals by month (window + CTE)
WITH monthly AS (
    SELECT strftime('%Y-%m', service_date) AS service_month,
           SUM(billed_amount)  AS total_billed,
           SUM(allowed_amount) AS total_allowed,
           SUM(paid_amount)    AS total_paid,
           COUNT(*)            AS claim_count
    FROM claims GROUP BY 1
)
SELECT *, ROUND(100.0 * total_paid / NULLIF(total_billed, 0), 2) AS paid_to_billed_pct,
       LAG(total_paid) OVER (ORDER BY service_month) AS prev_month_paid
FROM monthly ORDER BY service_month;
