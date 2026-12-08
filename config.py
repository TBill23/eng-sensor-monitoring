"""Load and check config.json.

The program cannot run safely without a valid configuration (for example,
without a finite timeout), so any problem stops it with a clear ValueError.
"""
import json
import math
from pathlib import Path
from typing import Any, TypeGuard

# For every sensor type: which limits must be present in "thresholds".
REQUIRED_LIMITS: dict[str, list[str]] = {
    "temperature": ["min", "max"],
    "humidity": ["min", "max"],
    "energy": ["max"],
}


def is_number(value: Any) -> TypeGuard[float]:
    """Return True for a finite int or float.

    type() is used instead of isinstance() on purpose: True and False are
    also ints in Python, and a bool must not count as a number here.
    TypeGuard tells the type checker that value is a number when this is True.
    """
    return type(value) in (int, float) and math.isfinite(value)


def check_config(config: Any) -> dict[str, Any]:
    """Check an already parsed config. Raise ValueError if something is wrong.

    :param config: the content of config.json as a dict
    :return: the same dict, so the call can be used in an assignment
    """
    if not isinstance(config, dict):
        raise ValueError("config must be a JSON object")

    workers = config.get("max_workers")
    if type(workers) is not int or workers < 1:
        raise ValueError(f"max_workers must be a positive integer, got {workers!r}")

    timeout = config.get("timeout_seconds")
    if not is_number(timeout) or timeout <= 0:
        raise ValueError(f"timeout_seconds must be a positive finite number, got {timeout!r}")

    thresholds = config.get("thresholds")
    if not isinstance(thresholds, dict):
        raise ValueError('config must have a "thresholds" object')

    for sensor_type, needed in REQUIRED_LIMITS.items():
        section = thresholds.get(sensor_type)
        if not isinstance(section, dict):
            raise ValueError(f"thresholds for {sensor_type!r} are missing")
        for key in needed:
            if not is_number(section.get(key)):
                raise ValueError(f"thresholds[{sensor_type!r}][{key!r}] must be a finite number")
        if "min" in needed and section["min"] >= section["max"]:
            raise ValueError(f"thresholds[{sensor_type!r}]: min must be below max")

    return config


def load_config(path: str | Path) -> dict[str, Any]:
    """Read config.json from path and check it.

    :raises OSError: if the file cannot be opened
    :raises json.JSONDecodeError: if the file is not valid JSON
    :raises ValueError: if a value is invalid
    """
    with open(path, encoding="utf-8") as file:
        config = json.load(file)
    return check_config(config)
