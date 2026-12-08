"""Command line demo: choose the input file and the execution mode.

Examples:
    python main.py
    python main.py --readings SHARED_DATA/readings_faults.csv --mode concurrent
    python main.py --readings SHARED_DATA/readings_benchmark.csv --repeat 5
"""
import argparse
import logging
import statistics
import sys
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

from collectors import collect_concurrent, collect_sequential
from config import load_config
from loaders import load_sensors, read_readings
from processing import Result
from reports import export_csv, export_json, summarize

COLLECTORS = {
    "sequential": collect_sequential,
    "concurrent": collect_concurrent,
}


def parse_arguments(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Sensor Monitoring System")
    parser.add_argument("--readings", default="SHARED_DATA/readings.csv")
    parser.add_argument("--sensors", default="SHARED_DATA/sensors.csv")
    parser.add_argument("--config", default="SHARED_DATA/config.json")
    parser.add_argument("--mode", choices=["sequential", "concurrent", "both"], default="both")
    parser.add_argument("--repeat", type=int, default=1,
                        help="run each mode this many times and report the median time")
    parser.add_argument("--out", default="output", help="folder for the report files")
    args = parser.parse_args(argv)
    if args.repeat < 1:
        parser.error("--repeat must be at least 1")
    return args


def timed_run(collect: Callable[..., list[Result]], readings: list[dict], sensors: dict,
              config: dict[str, Any], repeat: int) -> tuple[list[Result], list[float]]:
    """Run one collector `repeat` times on the same input.

    :return: (results of the last run, list of measured times in seconds)
    """
    times: list[float] = []
    results: list[Result] = []
    for _ in range(repeat):
        start = time.perf_counter()
        results = collect(readings, sensors, config)
        times.append(time.perf_counter() - start)
    return results, times


def print_summary(input_file: str, summary: dict[str, Any], timings: dict[str, Any],
                  equal: bool | None) -> None:
    counts = summary["counts"]
    print(f"Input file: {input_file}")
    print(f"Counts:     healthy={counts['healthy']} alert={counts['alert']} "
          f"failed={counts['failed']} skipped={counts['skipped']}")
    print(f"Alerts:     {', '.join(summary['alert_ids']) or '-'}")
    for failure in summary["failures"]:
        print(f"Failed:     row {failure['row']} {failure['sensor_id']}: {failure['reason']}")
    for skipped in summary["skipped"]:
        print(f"Skipped:    row {skipped['row']} {skipped['sensor_id']}: {skipped['reason']}")
    for mode, seconds in timings.items():
        runs = ", ".join(f"{t * 1000:.1f}" for t in seconds["runs"])
        print(f"Time {mode:<11} median {seconds['median'] * 1000:.1f} ms  (runs: {runs})")
    if equal is not None:
        print(f"Sequential == concurrent: {equal}")


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    args = parse_arguments(argv)

    try:
        config = load_config(args.config)
    except (OSError, ValueError) as error:  # JSONDecodeError is a ValueError
        print(f"Invalid configuration {args.config}: {error}", file=sys.stderr)
        return 2
    try:
        sensors, problems = load_sensors(args.sensors)
        # Read the file once, so every run and both modes get the same input.
        readings = list(read_readings(args.readings))
    except OSError as error:
        print(f"Cannot read input file: {error}", file=sys.stderr)
        return 2

    modes = ["sequential", "concurrent"] if args.mode == "both" else [args.mode]
    results_by_mode = {}
    timings = {}
    for mode in modes:
        results, times = timed_run(COLLECTORS[mode], readings, sensors, config, args.repeat)
        results_by_mode[mode] = results
        timings[mode] = {"median": statistics.median(times), "runs": times}

    results = results_by_mode[modes[0]]
    equal = None
    if args.mode == "both":
        equal = results_by_mode["sequential"] == results_by_mode["concurrent"]

    summary = summarize(results)
    report = {
        "input_file": args.readings,
        "sensors_file": args.sensors,
        "mode": args.mode,
        "max_workers": config["max_workers"],
        "timeout_seconds": config["timeout_seconds"],
        "sensor_file_problems": [list(p) for p in problems],
        "summary": summary,
        "timings_seconds": timings,
        "sequential_equals_concurrent": equal,
    }

    out_dir = Path(args.out)
    out_dir.mkdir(exist_ok=True)
    name = Path(args.readings).stem
    export_csv(results, out_dir / f"{name}_sorted.csv")
    export_json(report, results, out_dir / f"{name}_report.json")

    print_summary(args.readings, summary, timings, equal)
    print(f"Reports:    {out_dir / (name + '_sorted.csv')}, {out_dir / (name + '_report.json')}")

    if equal is False:
        print("ERROR: the two modes gave different results", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
