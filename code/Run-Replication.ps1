param([string]$Python = "$PSScriptRoot\..\.venv\Scripts\python.exe")
$ErrorActionPreference = 'Stop'
$ProjectRoot = (Resolve-Path "$PSScriptRoot\..").Path
Push-Location $ProjectRoot
try {
    if (-not (Test-Path -LiteralPath $Python)) { throw 'Create the Python 3.13 .venv and install code/requirements-windows-py313.txt first.' }
    & $Python -B code/09_run_R.py code/R/00_restore_environment.R
    if ($LASTEXITCODE -ne 0) { throw 'Pinned R environment verification failed.' }
    & $Python -B qa/VERIFY_PACKAGE.py
    if ($LASTEXITCODE -ne 0) { throw 'Original-package verification failed.' }
    & $Python -B code/19_build_public_panel.py --output data/processed/panel_expansion_intermediate_v1.csv --validation-output outputs/panel_expansion_intermediate_validation_v1.json --baseline-output outputs/public_pilot_2020_exposure_v2.csv
    if ($LASTEXITCODE -ne 0) { throw 'Public panel reconstruction failed.' }
    & $Python -B code/32_build_panel_with_annual_flows.py --input data/processed/panel_expansion_intermediate_v1.csv --output data/processed/pilot_bank_quarter_input_v6.csv --audit-output data/processed/annual_to_quarter_flow_audit_v2.csv --validation-output outputs/public_pilot_validation_v6.json
    if ($LASTEXITCODE -ne 0) { throw 'Annual-to-quarter flow reconstruction failed.' }
    & $Python -B qa/validate_all_sources.py
    if ($LASTEXITCODE -ne 0) { throw 'Source integrity validation failed.' }
    & $Python -B qa/verify_hdb_feasibility.py
    if ($LASTEXITCODE -ne 0) { throw 'Quarantined HDB source review failed.' }
    & $Python -B qa/verify_literature_archive.py
    if ($LASTEXITCODE -ne 0) { throw 'Literature archive verification failed.' }
    & $Python -B code/37_audit_acb_numerator.py
    if ($LASTEXITCODE -ne 0) { throw 'ACB numerator definition reconciliation failed.' }
    & $Python -B code/38_build_expense_feasibility.py
    if ($LASTEXITCODE -ne 0) { throw 'Expense feasibility queue update failed.' }
    & $Python -B code/09_run_R.py code/R/03_run_analysis.R
    if ($LASTEXITCODE -ne 0) { throw 'Real-data audit/analysis failed; inspect dated logs.' }
    & $Python -B code/09_run_R.py code/R/04_public_pilot_descriptives.R
    if ($LASTEXITCODE -ne 0) { throw 'Public-pilot descriptive figures failed.' }
    & $Python -B code/09_run_R.py code/R/06_run_cost_decomposition.R
    if ($LASTEXITCODE -ne 0) { throw 'Cost-decomposition preflight failed.' }
    & $Python -B code/09_run_R.py code/R/07_exploratory_public_pilot.R
    if ($LASTEXITCODE -ne 0) { throw 'Exploratory pilot fits failed.' }
    & $Python -B qa/verify_exploratory_public_fits.py
    if ($LASTEXITCODE -ne 0) { throw 'Independent exploratory coefficient crosscheck failed.' }
    Write-Output 'CASA_WORKING_REPLICATION_OK: main inference remains gated; exploratory point estimates and decomposition preflight are separate.'
} finally { Pop-Location }
