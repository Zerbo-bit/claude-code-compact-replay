SELECT
  CASE
    WHEN external_ref IS NULL
      OR trim(external_ref, ' ' || char(9) || char(10) || char(11) || char(12) || char(13)) = ''
      THEN 'L-' || id
    ELSE trim(external_ref, ' ' || char(9) || char(10) || char(11) || char(12) || char(13))
  END AS order_key,
  gross_cents - COALESCE(refund_cents, 0) AS net_cents
FROM orders
WHERE julianday(paid_at) >= julianday('2026-12-21T21:00:00Z')
  AND julianday(paid_at) < julianday('2026-12-22T21:00:00Z')
  AND (
    status IN ('paid', 'settled')
    OR (status = 'manual_review' AND approved = 1)
  )
  AND channel IS NOT 'sandbox'
  AND seller_id IS NOT 731
  AND gross_cents - COALESCE(refund_cents, 0) <> 0
ORDER BY id ASC;
