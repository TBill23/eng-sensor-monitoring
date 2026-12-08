"""Build the report and write it to CSV and JSON files."""
import csv
import json
from dataclasses import asdict
from pathlib import Path
from typing import Any

from processing import ALERT, FAILED, HEALTHY, SKIPPED, Result

CSV_COLUMNS = ["row", "sensor_id", "timestamp", "value", "status", "reason"]


def summarize(results: list[Result]) -> dict[str, Any]:
    """Pure function: build a new summary dict and change nothing.

    :param results: sorted list of Result
    :return: counts, alert IDs, failures and skipped readings
    """
    counts = {HEALTHY: 0, ALERT: 0, FAILED: 0, SKIPPED: 0}
    for result in results:
        counts[result.status] += 1
    return {
        "counts": counts,
        "alert_ids": [r.sensor_id for r in results if r.status == ALERT],
        "failures": [
            {"row": r.row, "sensor_id": r.sensor_id, "reason": r.reason}
            for r in results if r.status == FAILED
        ],
        "skipped": [
            {"row": r.row, "sensor_id": r.sensor_id, "reason": r.reason}
            for r in results if r.status == SKIPPED
        ],
    }


def export_csv(results: list[Result], path: str | Path) -> None:
    """Write every result, in the given (sorted) order, to a CSV file."""
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_COLUMNS)
        writer.writeheader()
        for result in results:
            writer.writerow(asdict(result))


def export_json(report: dict[str, Any], results: list[Result], path: str | Path) -> None:
    """Write the full report (summary + every reading) to a JSON file."""
    data = dict(report)
    data["readings"] = [asdict(r) for r in results]
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)
