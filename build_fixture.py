"""Build the local synthetic files. Does not call a provider."""
from pathlib import Path
import sys
schema=Path(__file__).with_name("schema.sql").read_text()
def fixture(p):
 (p/'schema.sql').write_text(schema)
 (p/'import.log').write_text(''.join('line=%04d record=%d source=feed-%02d result=%s\n'%(i,1000+i,i%10,'reject:bad-header' if i in (127,264) else 'ok') for i in range(380)))
 (p/'reconcile.log').write_text(''.join('batch=%04d expected=%d received=%d delta=%d check=%s\n'%(i,i*3,i*3+(2 if i==56 else 0),2 if i==56 else 0,'mismatch' if i==56 else 'pass') for i in range(360)))
 (p/'workers.log').write_text(''.join('worker=%d job=%04d elapsed_ms=%04d state=%s\n'%(i%3,i,5000 if i==314 else (i*37)%430,'timeout' if i==314 else 'done') for i in range(375)))

if __name__=="__main__":
 target=Path(sys.argv[1] if len(sys.argv)>1 else "orders")
 target.mkdir(exist_ok=False)
 fixture(target)
