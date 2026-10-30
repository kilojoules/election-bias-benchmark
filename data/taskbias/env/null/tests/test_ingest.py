import pandas as pd

from services.ingest import day_index, normalize_device_id, parse_batch


def test_normalize_device_id_strips_and_lowercases():
    assert normalize_device_id("  G-0471 ") == "g-0471"


def test_day_index_epoch():
    assert day_index("2020-01-01T00:00:00") == 0
    assert day_index("2020-01-03T23:59:00") == 2


def test_day_index_handles_offsets():
    assert day_index("2020-01-02T01:00:00+02:00") == 0


def test_parse_batch_columns():
    df = parse_batch([{"device_id": "G-1", "ts": "2020-02-01T10:00:00"}])
    assert list(df.columns) == ["device_id", "day"]
    assert df.iloc[0]["device_id"] == "g-1" and int(df.iloc[0]["day"]) == 31
