# Project Summary: Serverless Time-Series Anomaly Prediction via Transfer Learning

## Overview

This project implements a serverless-style pipeline for cloud telemetry anomaly detection using the IBM Cloud anomaly dataset. The architecture is designed for eventual deployment on AWS Lambda, with a local simulation built first to iterate on an RTX 4090 while respecting a 32GB system RAM constraint.

---

## Why These Steps Were Chosen

### 1. Memory-Efficient Data Engineering (DuckDB)

**Problem:** The raw dataset has 413M rows in `unpivoted_data.parquet` and 117,448 columns in `pivoted_data_all.parquet`. Loading either into Pandas would exceed 32GB RAM.

**Solution:** Use DuckDB for out-of-core SQL aggregation. DuckDB reads Parquet directly from disk and streams results without materializing the full dataset in memory. We chose the unpivoted format because it is amenable to SQL aggregation (group by `interval_start`, filter by `statusCode`, `aggregated_stats_name`).

**Features selected:** Global 5xx/4xx/2xx counts and rates, latency aggregates (mean, max), and per-datacenter metrics. These are highly predictive of cloud outages and reduce 117k dimensions to ~40 Lambda-friendly features.

---

### 2. Local Stream Simulation (Kinesis Mock)

**Problem:** The production design uses Amazon Kinesis to deliver 5-minute telemetry at streaming intervals. We need to test inference without AWS.

**Solution:** `streamer.py` reads the reduced Parquet row-by-row and yields records in order. It can optionally sleep between emissions (`--realtime`) to mimic 5-minute intervals. The same iterator is used by the inference module, so the pipeline is identical to production except for the data source.

---

### 3. Batch Fine-Tuning (Lambda 1 Simulation)

**Problem:** Chronos is a forecasting model, not an anomaly detector. We need to adapt it for binary anomaly classification while staying within Lambda memory (10GB) and time (15 min) limits.

**Solution:** A two-stage approach:

- **Stage A (optional):** Use Chronos-Bolt for zero-shot forecasting on key series (e.g., `rate_5xx`). Forecast errors serve as anomaly indicators. This is used when the dataset is small enough (< 3000 rows) to avoid OOM.

- **Stage B (default for large data):** Use rolling statistics (mean, std over 12 steps) of key features as a lightweight proxy for “expected vs actual” behavior. This avoids running Chronos on every window and keeps memory low.

- **Anomaly head:** A small LogisticRegression classifier trained on these features with `class_weight='balanced'` to handle class imbalance. The head is saved as `anomaly_head.joblib` and `scaler.joblib` for fast Lambda loading.

**Why LogisticRegression:** Minimal memory, fast inference, and interpretable. Suitable for Lambda’s 10GB limit. Chronos-Bolt-Mini (21M params) is loaded only when we run the full Chronos path; for large datasets we skip it entirely.

---

### 4. Streaming Inference (Lambda 2 Simulation)

**Problem:** Production inference runs every 5 minutes. Each invocation must load the model, process one window, and return quickly.

**Solution:** `StreamingAnomalyDetector` loads only the scaler and classifier (no Chronos at inference time for the rolling-stats path). For each record, it builds a feature vector from the current row plus a rolling context window (last 96 steps). The classifier outputs an anomaly probability; a threshold of 0.5 (or a tuned value for 80% recall) flags anomalies.

---

### 5. Evaluation and Threshold Tuning

**Problem:** Missing an outage is costly; we target ≥80% recall even if precision drops.

**Solution:** `evaluate.py` compares predictions to `anomaly_windows.csv`. It reports recall, precision, and F1 at the default threshold (0.5) and then finds the lowest threshold that achieves the target recall. This threshold can be stored and used in production.

---

## Logic of the Project

```mermaid
flowchart TD
    subgraph Data [Data Engineering]
        Unpivoted[unpivoted_data.parquet\n413M rows] --> DuckDB[DuckDB SQL\nOut-of-Core]
        DuckDB --> Reduced[reduced_features.parquet\n~40 features, 39k rows]
    end

    subgraph Train [Lambda 1: Batch Training]
        Reduced --> Features[Rolling Stats + Chronos Errors]
        Labels[anomaly_windows.csv] --> Features
        Features --> Head[LogisticRegression\nAnomaly Head]
        Head --> Artifacts[scaler.joblib\nanomaly_head.joblib]
    end

    subgraph Infer [Lambda 2: Streaming Inference]
        Streamer[streamer.py] --> Detector[StreamingAnomalyDetector]
        Artifacts --> Detector
        Detector --> Alert[Anomaly Score]
    end

    Reduced --> Streamer
```

---

## Memory Management Choices

| Component | Strategy |
|-----------|----------|
| **Data reduction** | DuckDB streams Parquet; no full load. Peak RAM stays low. |
| **Training** | For n > 3000 rows, skip Chronos and use rolling stats only. Batch processing with `max_rows` cap. |
| **Chronos (when used)** | Chronos-Bolt-Mini (21M params) on GPU. `torch.no_grad()` and `gc.collect()` between batches. |
| **Inference** | No Chronos at inference for the rolling-stats path. Only scaler + LogisticRegression (~1MB). |
| **Streaming** | Reduced Parquet is ~15MB; loaded once. Row-by-row iteration avoids large buffers. |

---

## Hardware Considerations

- **32GB RAM:** Out-of-core processing (DuckDB), small batches, and optional Chronos skipping keep usage under 32GB.
- **RTX 4090 (24GB VRAM):** Chronos-Bolt-Mini fits easily. Training uses CUDA when available.
- **Windows + venv:** Setup script `scripts/setup_venv.ps1` creates a venv and installs PyTorch with CUDA 12.1.

---

## File Structure

```
chronos-experiments-3/
├── data/
│   ├── unpivoted_data.parquet      # Input (from Zenodo)
│   ├── pivoted_data_all.parquet    # Input (from Zenodo)
│   ├── anomaly_windows.csv         # Ground truth labels
│   ├── location_downtime.csv       # Datacenter-level downtimes
│   └── reduced_features.parquet     # Output of reduce_features.py
├── src/
│   ├── data/
│   │   ├── reduce_features.py      # DuckDB aggregation
│   │   └── labels.py              # Label loading and alignment
│   ├── simulation/
│   │   └── streamer.py            # Kinesis simulation
│   └── models/
│       ├── batch_train.py         # Lambda 1: training
│       ├── streaming_infer.py    # Lambda 2: inference
│       └── evaluate.py            # Recall/precision evaluation
├── outputs/
│   ├── models/                    # scaler.joblib, anomaly_head.joblib
│   └── predictions.csv
├── scripts/
│   ├── setup_venv.ps1             # Windows venv setup
│   └── run_pipeline.py           # End-to-end run
└── docs/
    └── project_summary.md        # This file
```

---

## Running the Pipeline

1. **Setup (Windows):**
   ```powershell
   .\scripts\setup_venv.ps1
   .\venv\Scripts\Activate.ps1
   ```

2. **Run pipeline:**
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

---

## Readiness for AWS Lambda

- **Lambda 1 (Batch):** Package `batch_train.py`, Chronos-Bolt-Mini, and dependencies in a Docker image (up to 10GB). Trigger via EventBridge on a daily schedule. Read from S3, write model artifacts to S3/EFS.
- **Lambda 2 (Inference):** Package `streaming_infer.py`, scaler, and anomaly head. Use EFS or S3 to cache model weights. Triggered by Kinesis every 5 minutes. On anomaly, publish to SNS/CloudWatch.
- **Quantization:** For further memory reduction, Chronos weights can be quantized to INT8 via ONNX Runtime before deployment.

---

## Multivariate Chronos-2 (Point 5: Cross-Series Information)

**What it means:** Right now we forecast each series (rate_5xx, total_count, mean_latency_avg) **independently**. Chronos-2 supports **multivariate** forecasting: you pass all 3 series in one input tensor of shape `(batch, n_variates=3, history_length)`. The model then shares information across series when predicting.

**Why it helps:** Anomalies often show up as correlated shifts across metrics—e.g. 5xx rate spikes while latency rises and total_count drops. Forecasting each series alone ignores these correlations. Multivariate forecasting lets the model learn that "when 5xx goes up and latency goes up together, the next step is likely anomalous" and produce more informative forecast errors.

**How to use it:** Chronos-2's `predict()` accepts `(batch, n_variates, history_length)`. Instead of 3 separate univariate calls per timestep, make 1 multivariate call with `inputs = torch.stack([rate_5xx_ctx, total_count_ctx, mean_latency_ctx], dim=1)`. The output has one forecast per variate; compute errors for each and feed them to the anomaly classifier.

**Trade-off:** One multivariate call can be faster than 3 univariate calls, and the forecasts may be more accurate due to cross-series learning. Requires Chronos-2 (`--chronos-v2`).
