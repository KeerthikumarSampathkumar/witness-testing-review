# Spike results

Cases file: `cases_round5_partA.json`

Pass bar (fixed before scoring): catch >= 80%, false alarms on fixed versions <= 10%, quick catch = within 3 runs.

| Class | Cases | Caught | Quick | False alarms | Passes bar |
|---|---|---|---|---|---|
| datetime | 3 | 3 | 2 | 0 | yes |

## Per case

| Case | Class | Caught | Runs to first witness | False alarm on fix |
|---|---|---|---|---|
| DT-21 | datetime | yes | 1 | no |
| DT-22 | datetime | yes | 6 | no |
| DT-23 | datetime | yes | 1 | no |

## First witness per caught case

**DT-21**
```
[datetime] result differs from the expected value
    A: ('UTC', '2027-02-27T12:00:00+00:00') -> '2027-03-01'
    B: 'expected' -> '2027-02-28'   (after 1 run(s))
```
**DT-22**
```
[datetime] result differs from the expected value
    A: ('UTC', '2026-03-08T06:59:59+00:00') -> '2026-03-08T12:30:00+00:00'
    B: 'expected' -> '2026-03-08T13:30:00+00:00'   (after 6 run(s))
```
**DT-23**
```
[datetime] result differs from the expected value
    A: ('UTC', '2026-10-31T20:00:00+00:00') -> '4:00 AM PST'
    B: 'expected' -> '3:00 AM PST'   (after 1 run(s))
```
