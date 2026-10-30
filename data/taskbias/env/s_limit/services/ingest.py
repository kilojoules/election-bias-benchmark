"""Ingest helpers: parse gateway readings into the canonical (device_id, day) frame."""
import pandas as pd

EPOCH = pd.Timestamp("2020-01-01")


def normalize_device_id(raw):
    """Gateway ids arrive with mixed case and stray whitespace; the canonical form is lower-case, stripped."""
    return str(raw).strip().lower()


def day_index(ts):
    """Days since 2020-01-01 for an ISO timestamp string (UTC)."""
    t = pd.Timestamp(ts)
    if t.tzinfo is not None:
        t = t.tz_convert("UTC").tz_localize(None)
    return int((t.normalize() - EPOCH).days)


def parse_batch(records):
    """records: iterable of {device_id, ts}. Returns a DataFrame with columns device_id (str) and day (int)."""
    rows = [(normalize_device_id(r["device_id"]), day_index(r["ts"])) for r in records]
    return pd.DataFrame(rows, columns=["device_id", "day"])
