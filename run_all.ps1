# Rebuild every table and figure of the replication package (PowerShell).
# Usage:  pwsh -File run_all.ps1
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'dependency installation failed' }

if (-not $env:RSCRIPT) {
    $found = Get-Command Rscript -ErrorAction SilentlyContinue
    if ($found) {
        $env:RSCRIPT = $found.Source
    } else {
        Write-Warning 'Rscript is not on PATH; set $env:RSCRIPT to the full path to run the figures.'
    }
}

python reproduce.py all
if ($LASTEXITCODE -ne 0) { throw 'reproduce.py all failed' }

Write-Host ''
Write-Host 'Verifying that every artefact reproduces ...'
python verify_outputs.py
exit $LASTEXITCODE
