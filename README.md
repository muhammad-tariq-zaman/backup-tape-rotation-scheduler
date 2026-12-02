# backup-tape-rotation-scheduler

Schedule backup tape rotations and flag tapes to retire: each row gives a tape, its pool (daily/weekly/monthly), last-used date, use count and status — rotation intervals are daily 1 day, weekly 7 days, monthly 30 days — a tape is RETIRE at 100 or more uses or when its status is retired, DUE when its next rotation date is on or before the reference date (which defaults to the latest last-used date in the file, overridable with --as-of), otherwise OK.

Sample input is included (sample-tapes.csv with six tapes, three due).

## How to run

```sh
python3 main.py sample-tapes.csv
```

## Example output

```
Reference date: 2026-11-16
TAPE-006: RETIRE - status retired
TAPE-004: RETIRE - 101 use(s), weekly pool
TAPE-005: DUE - next rotation 2026-10-31 (monthly pool, last used 2026-10-01)
TAPE-002: DUE - next rotation 2026-11-11 (daily pool, last used 2026-11-10)
TAPE-003: DUE - next rotation 2026-11-15 (weekly pool, last used 2026-11-08)
TAPE-001: OK - next rotation 2026-11-17 (daily pool, last used 2026-11-16)
2 retire, 3 due, 1 ok out of 6 tape(s).
```

Standard library only. Run the tests with `python3 -m unittest discover`.
