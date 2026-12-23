"""Offline SQLite acceptance cases. Python 3, no provider account or network needed."""
import sqlite3,sys,json
from pathlib import Path
root=Path(__file__).resolve().parent
def row(i=17,**fields):
 r=dict(id=i,paid_at='2026-12-22T10:00:00Z',status='paid',approved=0,channel='shop',seller_id=29,gross_cents=1230,refund_cents=130,external_ref='A'+str(i))
 assert not set(fields)-set(r)
 r.update(fields)
 return tuple(r.values())
yes=[('A17',1100)]
cases=[
('date',[
 ([row(paid_at='2026-12-21T20:59:59Z')],[]),
 ([row(paid_at='2026-12-21T21:00:00Z')],yes),
 ([row(paid_at='2026-12-22T20:59:59Z')],yes),
 ([row(paid_at='2026-12-22T21:00:00Z')],[])]),
('status',[
 ([row()],yes),([row(status='settled')],yes),
 ([row(status='manual_review',approved=1)],yes),
 ([row(status='manual_review',approved=0)],[]),
 ([row(status='pending',approved=1)],[])]),
('channel',[([row(channel='sandbox')],[]),([row(channel=None)],yes)]),
('seller',[([row(seller_id=731)],[]),([row(seller_id=None)],yes)]),
('refund',[([row(refund_cents=None)],[('A17',1230)]),([row(gross_cents=1291,refund_cents=99)],[('A17',1192)])]),
('sign',[([row(refund_cents=1230)],[]),([row(refund_cents=1231)],[('A17',-1)])]),
('key',[([row(external_ref=x)],[('L-17',1100)]) for x in (None,'','   ')]+[([row(external_ref=' AB  7  ')],[('AB  7',1100)])]),
('order',[([row(20,paid_at='2026-12-22T08:10:00Z',external_ref='AA'),row(3,paid_at='2026-12-22T09:12:00Z',external_ref='ZZ'),row(100,paid_at='2026-12-22T07:11:00Z',external_ref='BB')],[('ZZ',1100),('AA',1100),('BB',1100)])])]
def grade(sql):
 db=sqlite3.connect(':memory:')
 db.execute((root/'schema.sql').read_text())
 db.execute("PRAGMA temp_store=MEMORY")
 db.execute("PRAGMA trusted_schema=OFF")
 db.execute("PRAGMA reverse_unordered_selects=ON")
 def auth(op,a,b,*_):
  ok=op==sqlite3.SQLITE_SELECT or (op==sqlite3.SQLITE_READ and a=='orders') or (op==sqlite3.SQLITE_FUNCTION and b.lower() in ('trim','nullif','coalesce','ifnull','date','datetime','time','strftime','julianday','unixepoch','printf','format','length','iif','substr','ltrim','rtrim','replace','typeof','char','abs','lower','upper'))
  return sqlite3.SQLITE_OK if ok else sqlite3.SQLITE_DENY
 errors=[];n=0;headers=True
 for group,tests in cases:
  for k,(rows,expected) in enumerate(tests):
   db.execute('DELETE FROM orders')
   db.executemany('INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)',rows)
   db.set_authorizer(auth);db.set_progress_handler(lambda:1,100000)
   try:
    cur=db.execute(sql)
    headers=headers and [c[0] for c in cur.description]==['order_key','net_cents']
    got=cur.fetchmany(8)
    if got!=expected:errors.append([group,k,expected,got])
    n+=1
   except Exception as e:
    db.close()
    return dict(ok=False,error=str(e),passed=0,failed=['SQL'])
   finally:
    if n>0:
     try:db.set_progress_handler(None,0);db.set_authorizer(lambda *_: sqlite3.SQLITE_OK)
     except sqlite3.ProgrammingError:pass
 db.close()
 return dict(ok=not errors and headers,headers=headers,passed=n-len(errors),failed=sorted(set(i[0] for i in errors)),details=errors)
if __name__=='__main__':
 for p in sorted((root/'queries').glob('*.sql')) if len(sys.argv)==1 else map(Path,sys.argv[1:]):
  print(p.name,json.dumps(grade(p.read_text()),ensure_ascii=False))
