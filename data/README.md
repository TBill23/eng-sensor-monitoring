# Our own test data

These files are **ours**, not the instructor's (the originals are in
`SHARED_DATA/` and are never changed).

| File | Purpose |
|---|---|
| `sensors_no_delay.csv` | same 12 sensors as `SHARED_DATA/sensors.csv`, but every `delay_ms` is 0. Used to measure the pure overhead of the thread pool when there is no waiting to overlap. |

Example:

```
python main.py --readings SHARED_DATA/readings_benchmark.csv --sensors data/sensors_no_delay.csv --repeat 7
```
