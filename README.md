# Sensor Monitoring System

Advanced Python Programming – Final Project (Engineering track).

The program reads simulated temperature, humidity and energy sensors from
files, checks every reading, raises alerts for out-of-range values, and
writes a report. The same batch runs **sequentially** and **concurrently**
(`ThreadPoolExecutor`). The two modes must give exactly the same result,
and both are timed with `time.perf_counter()`.

## Group

| | |
|---|---|
| Group ID | ENG_GroupXX *(TODO: fill in from the roster)* |
| Members | Vasileios Tselios · *(TODO: other members, names as in the roster)* |
| Contributions | *(TODO: who did what)* |

## Requirements

- Python 3.11 or newer (tested with 3.14). Only the standard library is used.
- For the tests and the type check only: `python -m pip install -r requirements-dev.txt`
  (pytest and mypy)

## Run

Run every command from the project folder.

```
python main.py
python main.py --readings SHARED_DATA/readings_extended.csv
python main.py --readings SHARED_DATA/readings_faults.csv --mode concurrent
python main.py --readings SHARED_DATA/readings_benchmark.csv --repeat 3
```

| Option | Default | Meaning |
|---|---|---|
| `--readings` | `SHARED_DATA/readings.csv` | input readings file |
| `--sensors` | `SHARED_DATA/sensors.csv` | sensor definitions |
| `--config` | `SHARED_DATA/config.json` | workers, timeout, thresholds |
| `--mode` | `both` | `sequential`, `concurrent` or `both` (compares them) |
| `--repeat` | `1` | runs per mode; the median time is reported |
| `--out` | `output` | folder for the report files |

Each run writes `output/<input>_sorted.csv` (all readings, sorted) and
`output/<input>_report.json` (counts, alerts, failures, skipped readings,
timings, and whether both modes were equal). The exit code is 2 for an
invalid configuration and 1 if the two modes disagree.

## Test

```
python -m pytest
python -m mypy *.py
```

48 tests with real assertions: normal cases, boundaries, failures,
equivalence of the two modes, and the regression test for bug 1.
`mypy` checks the type hints of every module (no issues).

## Project structure

| File | Responsibility |
|---|---|
| `config.py` | load and validate `config.json` |
| `sensors.py` | abstract `Sensor`, three subclasses, pure `is_out_of_range()` |
| `loaders.py` | build sensors from `sensors.csv`; generator for readings |
| `processing.py` | `process_reading()` and the frozen `Result` dataclass |
| `collectors.py` | sequential and concurrent collectors, one sort rule |
| `reports.py` | pure `summarize()`, CSV and JSON export |
| `main.py` | command line demo and benchmark |
| `docs/uml.md` | UML class diagram |
| `docs/BUG_LOG.md` | real bug: symptom, cause, fix, regression test |
| `data/` | our own extra input (`sensors_no_delay.csv`) for the overhead test |
| `report/` | the 3-page report: `report.html` (source) and the PDF |
| `output/` | reports generated from the four instructor files |

## How a reading is checked

The checks run in this order. The first one that fails decides, and the
other readings are still processed.

| # | Check | If it fails |
|---|---|---|
| 1 | sensor exists | failed – `UNKNOWN_SENSOR` |
| 2 | sensor is enabled | skipped – `DISABLED` |
| 3 | value is a finite number | failed – `BAD_VALUE` |
| 4 | timestamp is valid ISO | failed – `BAD_TIMESTAMP` |
| 5 | device answers within `timeout_seconds` | failed – `TIMEOUT` |
| 6 | value inside the limits | `alert`, otherwise `healthy` |

Limits come from `config.json`. The limits themselves are normal values
(T=30, H=20, E=500 are not alerts).

## Results (instructor files)

| Input | healthy | alert | failed | skipped | Alerts |
|---|---|---|---|---|---|
| `readings.csv` | 2 | 2 | 0 | 0 | H01, T02 |
| `readings_extended.csv` | 3 | 3 | 1 (T99 timeout) | 1 (T05) | E03, H03, T04 |
| `readings_faults.csv` | 1 | 0 | 4 | 1 (T05) | – |

In every file, sequential == concurrent is `True`.

Timings measured on our laptop (Windows 11, Python 3.14, 4 workers,
median of repeated runs with `--repeat`):

| Input | Sequential | Concurrent |
|---|---|---|
| `readings.csv` (4 readings) | 561.5 ms | 182.1 ms |
| `readings_extended.csv` (8) | 1992.8 ms | 1173.0 ms |
| `readings_faults.csv` (6) | 1181.4 ms | 1002.3 ms |
| `readings_benchmark.csv` (80) | 12432.8 ms | 3160.1 ms |
| `readings_benchmark.csv` with `data/sensors_no_delay.csv` | 0.2 ms | 1.7 ms |

**Why threads help here:** the work is I/O-bound. A reading spends its
time *waiting* for the simulated device (`time.sleep`), and while one
thread waits, others can wait too. With 4 workers the 80 benchmark
readings take about a quarter of the sequential time. For the 4 baseline
readings, concurrent time is the slowest sensor (E01, 180 ms) plus a few
milliseconds of overhead.

**Why it can be slower:** creating the pool and handing out tasks costs
time. With very small or zero delays this overhead is larger than the
waiting we save. Measured with our no-delay sensors file, concurrent mode
is about 8 times slower (1.7 ms vs 0.2 ms). In `readings_faults.csv`
the gain is small because one sensor (T99) alone needs the full 1 s timeout.

## Design notes

- **Timeout:** `Sensor.read()` waits at most `timeout_seconds`
  (`min(delay, timeout)`), so a slow sensor never keeps a thread busy and
  the clock starts when a worker begins the read, not when the task is
  queued. Simply leaving an `as_completed` loop would leave the thread running.
- **Safe results:** threads share no counters or lists. Each worker returns
  its own frozen `Result`; `pool.map()` gives them to the main thread.
- **Same logic in both modes:** both collectors call `process_reading()`
  and sort with `(timestamp, sensor_id, row)`.

## Limitations

- Devices are simulated with `time.sleep`; there is no real hardware or network.
- Timestamps are compared as text for sorting. This is correct for the ISO
  format in the files, and invalid timestamps sort after valid ones.
- A duplicated reading (same sensor and timestamp twice) is kept twice;
  the task does not define it as an error.
- Timings depend on the computer and change slightly between runs.

## Build the submission files

```
git archive --format=zip -o ENG_GroupXX_PROJECT.zip HEAD
```

The report PDF is rebuilt from `report/report.html` by printing it to PDF
(A4, no headers) in Chrome or Edge.

## AI use

AI was used. See `AI_PROMPTS.md`.
