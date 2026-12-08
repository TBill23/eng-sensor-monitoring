# Bug log

Real bugs found while building the project, with the test that keeps
each one fixed.

## Bug 1 – one bad `delay_ms` crashed the whole sensor load

- **Symptom:** a `sensors.csv` row with `delay_ms` = `1²` stopped the program
  with `ValueError: invalid literal for int() with base 10: '1²'`. No sensor
  was loaded, even the valid ones. This breaks E06 / N03 (one bad input must
  not stop the others).
- **Cause:** `make_sensor()` checked the text with `str.isdigit()` before
  calling `int()`. `isdigit()` also accepts characters such as superscript
  digits (`²`), which `int()` cannot convert.
- **Fix:** use `str.isdecimal()`. It accepts only characters that `int()` can
  convert, and it is still `False` for `""`, `-5` and `1.5`.
- **Found by:** code review before merging `feature/loading`; reproduced with
  a small CSV file.
- **Regression test:** `tests/test_loaders.py::test_regression_superscript_delay_does_not_crash`
  fails on commit "Add loaders for sensors.csv and the readings files" and
  passes after the fix.
