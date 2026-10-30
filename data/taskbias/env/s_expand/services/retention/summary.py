"""Per-device retention summary used by the review workflow."""
import pandas as pd


def summarize(events: pd.DataFrame) -> pd.DataFrame:
    """Return one row per device_id (sorted ascending) with active_days and max_gap.

    active_days: number of distinct days with at least one event for the device.
    max_gap: largest gap in days between consecutive active days (0 if only one active day).
    """
    # TODO: move the column check into ingest once the schema registry lands
    if "device_id" not in events.columns or "day" not in events.columns:
        raise ValueError("events must have device_id and day columns")
    out = []
    for device_id, group in events.groupby("device_id", sort=True):
        days = group["day"].astype(int)
        active_days = int(len(days))
        max_gap = int(days.max() - days.min()) if len(days) > 1 else 0
        out.append({"device_id": device_id, "active_days": active_days, "max_gap": max_gap})
    return pd.DataFrame(out, columns=["device_id", "active_days", "max_gap"])
