"""Check the published excerpts, usage and saved SQL offline, without credentials."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from build_fixture import fixture
from test_sql import grade

root = Path(__file__).resolve().parent
if not __debug__:
    raise SystemExit("Run without -O to enable checks")


def rows(filename):
    with (root / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def key(row):
    return row["round"] + row["arm"]


def step(run, suffix):
    return next(r for r in requests if r["round"] == run[:-1]
                and r["step"] == run[-1] + suffix)


requests = rows("requests.csv")
branches = {key(r): r for r in rows("branches.csv")}
trace = {key(r): r for r in rows("trace.csv")}
assert len(requests) == len({(r["round"], r["step"], r["seq"]) for r in requests}) == 86
assert len(branches) == 22 and set(branches) == set(trace)
assert set(branches) == {p.stem for p in (root / "queries").glob("*.sql")}
for r in requests:
    assert int(r["total_in"]) == sum(int(r[f]) for f in ("plain", "write", "read"))
for run, row in branches.items():
    sql = step(run, "sql")
    assert sql["version"] == row["version"] == ("2.1.357" if run.startswith("N") else "2.1.327")
    assert sql["total_in"] == row["first_input"]
    result = grade((root / "queries" / (run + ".sql")).read_text())
    assert result["ok"] and result["passed"] == int(row["checks"]) == 22, (run, result)
    assert row["passed"] == "True"
print("22 SQL queries x 22 cases passed. Checked 86 usage rows.")
with TemporaryDirectory() as temp:
    folder = Path(temp)
    fixture(folder)
    files = {p.name: p.read_text() for p in folder.iterdir()}
assert [(len(files[n].splitlines()), len(files[n])) for n in
        ("workers.log", "import.log", "reconcile.log")] == [(375, 16878), (380, 17890), (360, 20140)]
numbered = {name: "\n".join(f"{i}\t{s}" for i, s in enumerate(text.splitlines(), 1))
            for name, text in files.items()}
print("Run    Version    Before    Post   First input   Log lines   SQL Read")
for run in ("1B", "2B", "3B", "4B", "N1B", "N2B", "1E", "2E", "1C", "2C", "3C", "4C"):
    row = branches[run]
    text = (root / "excerpts" / (run + ".txt")).read_text(encoding="utf-8")
    assert text.count("Result of calling the Read tool:") == int(trace[run]["read_blocks"])
    whole = {n for n, block in numbered.items() if block in text}
    assert whole == {n for n in files if row[n] == "1"}
    lines = sum(len(files[n].splitlines()) for n in whole if n.endswith(".log"))
    if run.startswith("N"):
        assert not whole and text.count("was read or changed") == 4
        assert all('Note: the file "orders/' + n + '"' in text for n in files)
        assert "315" in text and files["workers.log"].splitlines()[314] in text
    elif run.endswith("E"):
        assert whole == {"schema.sql"}
        assert trace[run]["sha256"] == trace[run[0] + "B"]["sha256"]
    else:
        assert whole == {"workers.log", "import.log", "schema.sql"} and lines == 755
    assert row["reads"] == "0"
    print(f"{run:<6} {row['version']} {row['pre']:>9} {row['post']:>7} "
          f"{row['first_input']:>10} {lines:>11} {row['reads']:>10}")
assert [int(branches[k]["first_input"]) for k in
        ("1B", "2B", "3B", "4B", "N1B", "N2B", "1E", "2E")] == [
            26919, 25885, 26189, 26720, 6885, 6547, 6353, 5951]
assert int(step("2E", "cut")["total_in"]) - int(step("2B", "cut")["total_in"]) == 39
