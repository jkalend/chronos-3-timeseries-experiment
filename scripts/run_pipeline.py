"""
End-to-end pipeline: reduce -> train -> infer -> evaluate.
Run from project root with venv activated.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path


def run(script: Path, args: list[str], cwd: Path) -> int:
    return subprocess.run([sys.executable, str(script)] + args, cwd=cwd).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description="Run full pipeline")
    parser.add_argument("--chronos-bolt", action="store_true", help="Use Chronos-Bolt forecast errors in training")
    parser.add_argument("--chronos-v2", action="store_true", help="Use Chronos-2 instead of Chronos-Bolt")
    parser.add_argument("--chronos-multivariate", action="store_true", help="Chronos-2 multivariate mode (requires --chronos-v2)")
    parser.add_argument("--classifier", choices=["random_forest", "xgboost"], default="random_forest", help="Anomaly classifier")
    parser.add_argument("--max-rows", type=int, default=20000, help="Max rows for training (0 = use all, default: 20000)")
    parser.add_argument("--force-reduce", action="store_true", help="Re-run reduce step even if cached file exists")
    args = parser.parse_args()

    if args.chronos_multivariate and not args.chronos_v2:
        parser.error("--chronos-multivariate requires --chronos-v2")

    root = Path(__file__).resolve().parents[1]
    data_dir = root / "data"
    outputs = root / "outputs"
    outputs.mkdir(exist_ok=True)
    (outputs / "models").mkdir(exist_ok=True)

    max_rows = args.max_rows if args.max_rows > 0 else 0
    reduced_suffix = str(max_rows) if max_rows > 0 else "full"
    reduced_path = data_dir / f"reduced_features_{reduced_suffix}.parquet"

    train_args = ["--max-rows", str(max_rows)] if max_rows > 0 else ["--max-rows", "0"]
    if args.chronos_bolt:
        train_args.append("--chronos-bolt")
    if args.chronos_v2:
        train_args.append("--chronos-v2")
    if args.chronos_multivariate:
        train_args.append("--chronos-multivariate")
    train_args.extend(["--classifier", args.classifier])
    train_args.extend(["--reduced", str(reduced_path)])

    steps = []
    if not reduced_path.exists() or args.force_reduce:
        reduce_args = ["--output", str(reduced_path)]
        if max_rows > 0:
            reduce_args.extend(["--max-rows", str(max_rows)])
        steps.append((root / "src" / "data" / "reduce_features.py", reduce_args, "Reduce features"))
    else:
        print(f"\n--- Reduce features (cached: {reduced_path.name}) ---")
        print("Skipped - file already exists.")

    steps.extend([
        (root / "src" / "models" / "batch_train.py", train_args, "Batch train"),
        (root / "src" / "models" / "streaming_infer.py", ["--reduced", str(reduced_path), "--output", str(outputs / "predictions.csv")], "Streaming inference"),
        (root / "src" / "models" / "evaluate.py", [], "Evaluate"),
    ])

    for script, step_args, name in steps:
        print(f"\n--- {name} ---")
        if run(script, step_args, root) != 0:
            print(f"Failed: {name}")
            return 1
    print("\nPipeline complete.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
