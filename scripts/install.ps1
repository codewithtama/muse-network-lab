$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
python -m pip install -r requirements.txt
if (Get-Command agy -ErrorAction SilentlyContinue) {
  agy plugin validate --strict .
  agy plugin install .
} else {
  Write-Host "Antigravity CLI (agy) not found. Install Antigravity, then run: agy plugin install ."
}
