# Setup script for Windows - creates venv and installs dependencies
# Run from project root: .\scripts\setup_venv.ps1

$ErrorActionPreference = "Stop"
$ProjectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
Set-Location $ProjectRoot

# Create venv if not exists
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "Created virtual environment."
}

# Activate and install
& ".\venv\Scripts\Activate.ps1"

# PyTorch with CUDA 12.1 for RTX 4090
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121

# Rest of requirements
pip install -r requirements.txt

Write-Host "Setup complete. Activate with: .\venv\Scripts\Activate.ps1"
