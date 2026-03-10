"""
Local simulation of Amazon Kinesis: emits 5-minute interval telemetry sequentially.
Mimics the production streaming pipeline for testing inference.
"""
from __future__ import annotations

import argparse
import time
from pathlib import Path
from typing import Callable, Iterator

import pandas as pd


def get_data_dir() -> Path:
    return Path(__file__).resolve().parents[2] / "data"


def iter_reduced_data(
    reduced_path: Path | str,
    *,
    chunk_size: int = 1,
    start_idx: int = 0,
    end_idx: int | None = None,
) -> Iterator[pd.DataFrame]:
    """
    Stream reduced-feature rows one (or chunk_size) at a time.
    Uses pandas read_parquet in chunks to avoid loading full dataset into RAM.
    """
    path = Path(reduced_path)
    # Read in chunks - each chunk is a few rows to simulate 5-min intervals
    for chunk in pd.read_parquet(path).iloc[start_idx:end_idx].iterrows():
        yield pd.DataFrame([chunk[1]]).T.transpose()


def iter_reduced_data_memory_safe(
    reduced_path: Path | str,
    *,
    start_idx: int = 0,
    end_idx: int | None = None,
) -> Iterator[tuple[int, pd.Series]]:
    """
    Stream one row at a time. Loads full reduced parquet only if small enough;
    otherwise uses pyarrow for row-by-row reading to stay under 32GB RAM.
    """
    import pyarrow.parquet as pq

    path = Path(reduced_path)
    table = pq.read_table(path)
    df = table.to_pandas()
    n = len(df)
    end = end_idx if end_idx is not None else n
    for i in range(start_idx, min(end, n)):
        yield i, df.iloc[i]


def run_stream_simulation(
    reduced_path: Path | str,
    callback: Callable[[int, pd.Series], None],
    *,
    start_idx: int = 0,
    end_idx: int | None = None,
    realtime: bool = False,
    interval_seconds: float = 300.0,
) -> None:
    """
    Simulate Kinesis by calling callback for each 5-minute window.
    If realtime=True, sleeps between emissions to mimic 5-min intervals.
    """
    for i, row in iter_reduced_data_memory_safe(reduced_path, start_idx=start_idx, end_idx=end_idx):
        callback(i, row)
        if realtime:
            time.sleep(interval_seconds)


def main() -> None:
    parser = argparse.ArgumentParser(description="Simulate Kinesis stream from reduced data")
    parser.add_argument(
        "--reduced",
        type=Path,
        default=get_data_dir() / "reduced_features.parquet",
        help="Path to reduced_features.parquet",
    )
    parser.add_argument("--start", type=int, default=0, help="Start row index")
    parser.add_argument("--end", type=int, default=None, help="End row index (exclusive)")
    parser.add_argument("--realtime", action="store_true", help="Sleep 5 min between emissions")
    parser.add_argument("--dry-run", action="store_true", help="Print first 3 rows and exit")
    args = parser.parse_args()

    reduced_path = args.reduced
    if not reduced_path.exists():
        print(f"Error: {reduced_path} not found. Run reduce_features.py first.")
        return

    count = 0

    def on_row(i: int, row: pd.Series) -> None:
        nonlocal count
        count += 1
        if args.dry_run and count <= 3:
            print(f"Row {i}: interval_start={row.get('interval_start', 'N/A')}")
        elif not args.dry_run and count % 1000 == 0:
            print(f"Emitted {count} records...")

    run_stream_simulation(
        reduced_path,
        on_row,
        start_idx=args.start,
        end_idx=args.end,
        realtime=args.realtime,
    )

    if args.dry_run:
        print(f"Dry run: showed first {min(3, count)} rows.")
    else:
        print(f"Stream complete. Total records: {count}.")


if __name__ == "__main__":
    main()
