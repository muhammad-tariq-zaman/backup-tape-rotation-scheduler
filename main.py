"""Schedule backup tape rotations and flag tapes to retire.

Usage: python3 main.py sample-tapes.csv [--as-of YYYY-MM-DD]
CSV columns: tape_id,pool,last_used,uses,status. Rotation
intervals: daily 1 day, weekly 7 days, monthly 30 days. The
reference date defaults to the latest last_used date in the file
(--as-of overrides it). A tape is RETIRE when it has 100 or more
uses or its status is retired, DUE when its next rotation date is
on or before the reference date, otherwise OK. Results are sorted
by verdict, then by next rotation date, soonest first.
"""
import argparse, csv, sys
from datetime import date, timedelta

INTERVALS = {"daily": 1, "weekly": 7, "monthly": 30}
VERDICT_ORDER = {"RETIRE": 0, "DUE": 1, "OK": 2}

def _parse_date(text):
    year, month, day = text.strip().split("-")
    return date(int(year), int(month), int(day))

def schedule(rows, as_of=None):
    parsed = []
    skipped = 0
    for row in rows:
        try:
            tape = row["tape_id"].strip()
            pool = row["pool"].strip().lower()
            last_used = _parse_date(row["last_used"])
            uses = int(row["uses"])
            status = row["status"].strip().lower()
            if not tape or pool not in INTERVALS or uses < 0:
                raise ValueError("bad tape")
        except (KeyError, AttributeError, ValueError, TypeError):
            skipped += 1
            continue
        parsed.append({"tape": tape, "pool": pool, "last_used": last_used,
                       "uses": uses, "status": status,
                       "next": last_used + timedelta(days=INTERVALS[pool])})
    if as_of is None:
        as_of = max((t["last_used"] for t in parsed), default=date.today())
    out = []
    for t in parsed:
        if t["uses"] >= 100:
            verdict, detail = "RETIRE", f"{t['uses']} use(s), {t['pool']} pool"
        elif t["status"] == "retired":
            verdict, detail = "RETIRE", "status retired"
        elif t["next"] <= as_of:
            verdict = "DUE"
            detail = (f"next rotation {t['next']} ({t['pool']} pool, "
                      f"last used {t['last_used']})")
        else:
            verdict = "OK"
            detail = (f"next rotation {t['next']} ({t['pool']} pool, "
                      f"last used {t['last_used']})")
        out.append({"tape": t["tape"], "verdict": verdict, "detail": detail,
                    "next": t["next"]})
    out.sort(key=lambda t: (VERDICT_ORDER[t["verdict"]], t["next"]))
    return out, skipped, as_of

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path")
    parser.add_argument("--as-of", default=None)
    args = parser.parse_args(argv)
    as_of = _parse_date(args.as_of) if args.as_of else None
    with open(args.path, newline="", encoding="utf-8") as f:
        results, skipped, as_of = schedule(list(csv.DictReader(f)), as_of)
    print(f"Reference date: {as_of}")
    for r in results:
        print(f"{r['tape']}: {r['verdict']} - {r['detail']}")
    counts = {v: sum(1 for r in results if r["verdict"] == v)
              for v in VERDICT_ORDER}
    print(f"{counts['RETIRE']} retire, {counts['DUE']} due, {counts['OK']} "
          f"ok out of {len(results)} tape(s).")
    if skipped:
        print(f"Skipped {skipped} invalid row(s).")
    return 0

if __name__ == "__main__":
    sys.exit(main())
