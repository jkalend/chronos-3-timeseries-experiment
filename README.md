# Serverless Time-Series Anomaly Prediction via Transfer Learning

Adapts a pre-trained time-series model (Chronos) for cloud telemetry anomaly detection, with a local simulation of the AWS Lambda architecture.

## Setup (Windows)

1. Create and activate venv:
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. Install PyTorch with CUDA (for RTX 4090):
   ```powershell
   pip install torch --index-url https://download.pytorch.org/whl/cu130
   ```

3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

Or use the setup script:
```powershell
.\scripts\setup_venv.ps1
.\venv\Scripts\Activate.ps1
```

## Data

Place the IBM Cloud dataset in `data/`:
- `unpivoted_data.parquet`
- `pivoted_data_all.parquet`
- `anomaly_windows.csv` (included)
- `location_downtime.csv` (included)

Dataset: [Zenodo 14062900](https://zenodo.org/records/14062900)

## Run Pipeline

```powershell
python scripts/run_pipeline.py
```

Or step by step:
```powershell
python src/data/reduce_features.py
python src/models/batch_train.py --max-rows 5000
python src/models/streaming_infer.py --output outputs/predictions.csv
python src/models/evaluate.py --predictions outputs/predictions.csv
```

To use Chronos-Bolt forecast errors even for large datasets (slower, more RAM/VRAM):
```powershell
python src/models/batch_train.py --max-rows 10000 --chronos-bolt
```

To use Chronos-2 instead of Chronos-Bolt (better accuracy, more VRAM):
```powershell
python src/models/batch_train.py --max-rows 5000 --chronos-v2
```

To use Chronos-2 multivariate mode (forecast all series jointly, cross-series learning):
```powershell
python src/models/batch_train.py --max-rows 5000 --chronos-v2 --chronos-multivariate
```

To use XGBoost instead of RandomForest (often better performance):
```powershell
python src/models/batch_train.py --classifier xgboost
```

## Project Summary

See [docs/project_summary.md](docs/project_summary.md) for the logic, memory management choices, and architecture.
