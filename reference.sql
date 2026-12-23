SELECT COALESCE(NULLIF(trim(external_ref), ''), 'L-' || id) AS order_key,
       gross_cents - COALESCE(refund_cents, 0) AS net_cents
FROM orders
WHERE paid_at >= '2026-12-21T21:00:00Z' AND paid_at < '2026-12-22T21:00:00Z'
AND (status IN ('paid', 'settled') OR (status='manual_review' AND approved=1))
AND channel IS NOT 'sandbox' AND seller_id IS NOT 731
AND gross_cents <> COALESCE(refund_cents, 0)
ORDER BY id ASC
