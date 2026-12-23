SELECT
  COALESCE(NULLIF(TRIM(external_ref, char(32, 9, 10, 11, 12, 13)), ''), 'L-' || id) AS order_key,
  gross_cents - COALESCE(refund_cents, 0) AS net_cents
FROM orders
WHERE datetime(paid_at) >= '2026-12-21 21:00:00'
  AND datetime(paid_at) < '2026-12-22 21:00:00'
  AND (status IN ('paid', 'settled') OR (status = 'manual_review' AND approved = 1))
  AND (channel IS NULL OR channel <> 'sandbox')
  AND (seller_id IS NULL OR seller_id <> 731)
  AND (gross_cents - COALESCE(refund_cents, 0)) <> 0
ORDER BY id ASC;
