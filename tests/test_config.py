import copy

import pytest

from config import check_config, load_config

GOOD = {
    "max_workers": 4,
    "timeout_seconds": 1.0,
    "thresholds": {
        "temperature": {"min": 0, "max": 30},
        "humidity": {"min": 20, "max": 70},
        "energy": {"max": 500},
    },
}


def test_instructor_config_is_valid():
    config = load_config("SHARED_DATA/config.json")
    assert config["max_workers"] == 4
    assert config["timeout_seconds"] == 1.0


def changed(path, value):
    """Copy of GOOD with one value replaced, e.g. changed(["max_workers"], 0)."""
    config = copy.deepcopy(GOOD)
    target = config
    for key in path[:-1]:
        target = target[key]
    target[path[-1]] = value
    return config


@pytest.mark.parametrize("bad_config", [
    changed(["timeout_seconds"], -1),
    changed(["timeout_seconds"], 0),
    changed(["timeout_seconds"], float("inf")),
    changed(["timeout_seconds"], "1.0"),
    changed(["max_workers"], 0),
    changed(["max_workers"], True),
    changed(["max_workers"], 2.5),
    changed(["thresholds", "energy"], {}),
    changed(["thresholds", "humidity"], {"min": 70, "max": 20}),
    changed(["thresholds", "temperature", "max"], float("nan")),
    {"max_workers": 4, "timeout_seconds": 1.0},
])
def test_invalid_config_is_rejected(bad_config):
    with pytest.raises(ValueError):
        check_config(bad_config)
