# Data Dictionary — Experimentation & Marketing Targeting

## Part A: Cookie Cats (`cookie_cats.csv`, 90,189 rows)
| Column | Type | Description |
|---|---|---|
| `userid` | int | Unique player identifier (randomization unit) |
| `version` | string | Variant assignment: `gate_30` (control) or `gate_40` (treatment) |
| `sum_gamerounds` | int | Rounds played during first 14 days post-install (1 outlier `userid=6390605` at 49,854 removed) |
| `retention_1` | bool | Returned 1 day after install |
| `retention_7` | bool | Returned 7 days after install (primary metric) |

## Part B: UCI Bank Marketing (`bank-additional-full.csv`, 41,188 rows)
| Column | Type | Description |
|---|---|---|
| `age`, `job`, `marital`, `education` | int/str | Client demographics (`"unknown"` preserved as explicit category) |
| `contact`, `month`, `day_of_week` | str | Outreach channel (`cellular`/`telephone`) and timing |
| `campaign` | int | Number of contacts performed during this campaign for this client |
| `pdays`, `previous`, `poutcome` | int/str | Prior campaign history (`pdays=999` recoded to `previously_contacted=0`) |
| `emp.var.rate`, `cons.price.idx`, `cons.conf.idx`, `euribor3m`, `nr.employed` | float | Macroeconomic context indicators |
| `duration` | int | **DROPPED** — call duration in seconds is only known post-call (target leakage) |
| `y` | str | Target: subscribed to term deposit (`yes`/`no`) |
