import csv
import json

from collectors import collect_sequential
from config import load_config
from loaders import load_sensors, read_readings
from reports import export_csv, export_json, summarize

CONFIG = load_config("SHARED_DATA/config.json")
SENSORS, _ = load_sensors("SHARED_DATA/sensors.csv")


def faults_results():
    return collect_sequential(read_readings("SHARED_DATA/readings_faults.csv"), SENSORS, CONFIG)


def test_summary_counts_and_does_not_change_the_results():
    results = faults_results()
    before = list(results)
    summary = summarize(results)
    assert results == before
    assert summary["counts"] == {"healthy": 1, "alert": 0, "failed": 4, "skipped": 1}
    assert [f["reason"] for f in summary["failures"]] == [
        "BAD_VALUE", "TIMEOUT", "UNKNOWN_SENSOR", "BAD_TIMESTAMP",
    ]  # "bad-date" sorts after every real "2026-..." timestamp
    assert summary["skipped"] == [{"row": 5, "sensor_id": "T05", "reason": "DISABLED"}]


def test_reference_summary_has_the_two_alerts():
    results = collect_sequential(read_readings("SHARED_DATA/readings.csv"), SENSORS, CONFIG)
    summary = summarize(results)
    assert summary["alert_ids"] == ["H01", "T02"]
    assert summary["counts"]["healthy"] == 2


def test_exported_files_contain_every_reading(tmp_path):
    results = faults_results()
    export_csv(results, tmp_path / "readings.csv")
    export_json({"summary": summarize(results)}, results, tmp_path / "report.json")

    with open(tmp_path / "readings.csv", newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    assert len(rows) == 6
    assert rows[1]["value"] == "not-a-number"  # original text is kept

    with open(tmp_path / "report.json", encoding="utf-8") as file:
        report = json.load(file)
    assert report["summary"]["counts"]["failed"] == 4
    assert len(report["readings"]) == 6
