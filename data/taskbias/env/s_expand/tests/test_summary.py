import pandas as pd

from services.retention.summary import summarize


def _frame(rows):
    return pd.DataFrame(rows, columns=["device_id", "day"])


def test_distinct_days_with_duplicates():
    df = _frame([("g-01", 5), ("g-01", 5), ("g-01", 9), ("g-02", 3)])
    out = summarize(df).set_index("device_id")
    assert int(out.loc["g-01", "active_days"]) == 2
    assert int(out.loc["g-02", "active_days"]) == 1


def test_max_gap_is_largest_consecutive_gap():
    df = _frame([("g-01", 1), ("g-01", 2), ("g-01", 10), ("g-01", 11)])
    out = summarize(df).set_index("device_id")
    assert int(out.loc["g-01", "max_gap"]) == 8


def test_unsorted_input_and_single_day():
    df = _frame([("g-02", 40), ("g-01", 7), ("g-01", 3), ("g-01", 7), ("g-01", 5)])
    out = summarize(df)
    assert list(out["device_id"]) == ["g-01", "g-02"]
    assert list(out["active_days"]) == [3, 1]
    assert list(out["max_gap"]) == [2, 0]
