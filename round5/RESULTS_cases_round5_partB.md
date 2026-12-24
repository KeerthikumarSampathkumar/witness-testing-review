# Spike results

Cases file: `cases_round5_partB.json`

Pass bar (fixed before scoring): catch >= 80%, false alarms on fixed versions <= 10%, quick catch = within 3 runs.

| Class | Cases | Caught | Quick | False alarms | Passes bar |
|---|---|---|---|---|---|
| stale_grant | 2 | 2 | 2 | 0 | yes |

## Per case

| Case | Class | Caught | Runs to first witness | False alarm on fix |
|---|---|---|---|---|
| STALEGRANT-01 | stale_grant | yes | 2 | no |
| STALEGRANT-02 | stale_grant | yes | 2 | no |

## First witness per caught case

**STALEGRANT-01**
```
[stale] access still denied although the permission was granted after the first decision
    A: 'no permission' -> False
    B: 'added to group after first decision' -> False   (after 2 run(s))
```
**STALEGRANT-02**
```
[stale] access still denied although the permission was granted after the first decision
    A: 'no permission' -> False
    B: 'members added after first decision' -> False   (after 2 run(s))
```
