# run_tests.ps1
# This script sets up venv, installs requirements, then runs pytest.

$env:VENV_PATH = "$PWD\.venv"

if (-not (Test-Path $env:VENV_PATH)) {
    python -m venv $env:VENV_PATH
}

$python = "$env:VENV_PATH\Scripts\python.exe"
$pip = "$env:VENV_PATH\Scripts\pip.exe"

& $pip install -r requirements.txt
& $python -m pytest -q
