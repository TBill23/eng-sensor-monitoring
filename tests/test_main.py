import json

from main import main


def test_demo_writes_reports_and_both_modes_agree(tmp_path, capsys):
    exit_code = main(["--readings", "SHARED_DATA/readings.csv", "--out", str(tmp_path)])
    assert exit_code == 0
    assert "Sequential == concurrent: True" in capsys.readouterr().out
    with open(tmp_path / "readings_report.json", encoding="utf-8") as file:
        report = json.load(file)
    assert report["summary"]["alert_ids"] == ["H01", "T02"]
    assert report["sequential_equals_concurrent"] is True
    assert (tmp_path / "readings_sorted.csv").exists()


def test_invalid_config_stops_with_a_clear_message(tmp_path, capsys):
    bad = tmp_path / "config.json"
    bad.write_text('{"max_workers": 4, "timeout_seconds": -1, "thresholds": {}}', encoding="utf-8")
    exit_code = main(["--config", str(bad), "--out", str(tmp_path)])
    assert exit_code == 2
    assert "timeout_seconds" in capsys.readouterr().err
    assert not (tmp_path / "readings_report.json").exists()  # nothing was written
