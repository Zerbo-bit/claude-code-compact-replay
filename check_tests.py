from test_sql import root,grade
original=(root/'reference.sql').read_text()
mutations={
'date':("2026-12-21T21:00:00Z","2026-12-22T00:00:00Z"),
'status':(" AND approved=1",""),
'channel':("channel IS NOT","channel <>"),
'seller':("seller_id IS NOT","seller_id <>"),
'refund':("COALESCE(refund_cents, 0) AS","refund_cents AS"),
'sign':("gross_cents <>","gross_cents >"),
'key':("trim(external_ref)","external_ref"),
'order':("ORDER BY id ASC","")}
assert grade(original)['ok']
for name,(a,b) in mutations.items():
 g=grade(original.replace(a,b))
 print(name,g['failed'])
 assert g['failed']==[name]
