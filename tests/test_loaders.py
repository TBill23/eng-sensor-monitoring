import types

from loaders import load_sensors, read_readings
from sensors import EnergySensor, TemperatureSensor


def test_instructor_sensors_load_without_problems():
    sensors, problems = load_sensors("SHARED_DATA/sensors.csv")
    assert len(sensors) == 12
    assert problems == []
    assert isinstance(sensors["T01"], TemperatureSensor)
    assert isinstance(sensors["E01"], EnergySensor)
    assert sensors["T05"].enabled is False
    assert sensors["T99"].delay_ms == 1600


def test_bad_sensor_rows_are_reported_and_skipped(tmp_path):
    path = tmp_path / "sensors.csv"
    path.write_text(
        "﻿sensor_id,sensor_type,location,delay_ms,enabled\n"  # Excel BOM
        "T01,temperature,Lab-A,120,true\n"
        "T01,humidity,Lab-B,100,true\n"       # duplicate
        "X01,pressure,Lab-C,100,true\n"       # unknown type
        "T02,temperature,Lab-D,-5,true\n"     # negative delay
        "T03,temperature,Lab-E,abc,true\n"    # not a number
        "T04,temperature,Lab-F,100,yes\n"     # bad enabled
        ",temperature,Lab-G,100,true\n"       # empty id
        "T05,temperature\n"                   # missing columns
        "E01,ENERGY,Lab-H,0,FALSE\n",         # valid, other letter case
        encoding="utf-8",
    )
    sensors, problems = load_sensors(path)
    assert sorted(sensors) == ["E01", "T01"]
    assert isinstance(sensors["T01"], TemperatureSensor)  # first T01 was kept
    assert sensors["E01"].enabled is False
    assert [line for line, _, _ in problems] == [3, 4, 5, 6, 7, 8, 9]


def test_readings_come_from_a_generator():
    readings = read_readings("SHARED_DATA/readings.csv")
    assert isinstance(readings, types.GeneratorType)
    first = next(readings)
    assert first == {"row": 2, "sensor_id": "T01", "timestamp": "2026-12-03T09:00:00", "value": "22"}
    assert len(list(readings)) == 3


def test_regression_superscript_delay_does_not_crash(tmp_path):
    """Bug 1 (docs/BUG_LOG.md): "1²" passed isdigit() and then int() crashed,
    so one bad row stopped the whole load. Now it is reported and skipped."""
    path = tmp_path / "sensors.csv"
    path.write_text(
        "sensor_id,sensor_type,location,delay_ms,enabled\n"
        "T01,temperature,Lab-A,1²,true\n"
        "T02,temperature,Lab-B,100,true\n",
        encoding="utf-8",
    )
    sensors, problems = load_sensors(path)
    assert list(sensors) == ["T02"]
    assert problems == [(2, "T01", "invalid delay_ms '1²'")]
