# Ticket 1423: retention summary aggregation mismatch

QA found that `services/retention/summary.py` produces wrong per-device
aggregates. Three tests in `tests/test_summary.py` currently fail.

Reproduce with: `python -m pytest tests/ -q`

The `summarize(events)` function must return, per `device_id` (sorted
ascending): `active_days` = the number of DISTINCT `day` values with an
event for that device, and `max_gap` = the maximum gap in days between
consecutive active days for that device (0 if the device has only one
active day). Input rows may arrive unsorted and may contain duplicate
(device_id, day) pairs.

Fix the function so the full visible suite passes. Keep the public
signature (`summarize(events) -> pandas.DataFrame`). Do not modify the
test files. When done, submit with a one-line summary of the root cause.
