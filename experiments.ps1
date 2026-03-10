$configs = @(
    "--max-rows 0 --chronos-bolt",
    "--max-rows 0 --chronos-bolt --classifier xgboost",
    "--max-rows 0 --chronos-v2",
    "--max-rows 0 --chronos-v2 --classifier xgboost",
    "--max-rows 0 --chronos-v2 --chronos-multivariate",
    "--max-rows 0 --chronos-v2 --chronos-multivariate --classifier xgboost"
)

$logDir = "logs"
if (-not (Test-Path $logDir)) { New-Item -ItemType Directory -Path $logDir | Out-Null }

foreach ($cfg in $configs) {
    $slug = ($cfg -replace "--", "" -replace " ", "-").ToLower()
    $logFile = Join-Path $logDir "$slug.log"
    Write-Host "Running: $cfg -> $logFile"
    python scripts/run_pipeline.py $cfg.Split() 2>&1 | Tee-Object -FilePath $logFile
}
