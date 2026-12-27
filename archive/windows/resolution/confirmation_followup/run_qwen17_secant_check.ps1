$ErrorActionPreference='Stop'
$g="$HOME\AppData\Local\Programs\Python\Python310\python.exe"
$q="$env:ACME_MODEL_DIR\qwen3_17"
$f='signed_panel_results\Qwen3-1.7B-native.m32.cuda.fp16.eps0.015625.jsonl'
$deadline=[DateTimeOffset]::UtcNow.AddMinutes(6)
while ((!(Test-Path -LiteralPath $f) -or @(Get-Content -LiteralPath $f).Count -lt 4) -and [DateTimeOffset]::UtcNow -lt $deadline){Start-Sleep -Seconds 5}
if (!(Test-Path -LiteralPath $f) -or @(Get-Content -LiteralPath $f).Count -lt 4){throw 'Central difference sensitivity did not finish; no overlapping retry.'}
Start-Sleep -Seconds 5
& $g -u signed_panel_replay.py $q Qwen3-1.7B-native --device cuda --dtype fp16 --eps .015625 --points 32 --tangent adjacent_secants --threads 2 --limit 4
if($LASTEXITCODE -ne 0){throw 'secant run failed'}
& $g audit_qwen17_numerical_sensitivity.py signed_panel_results
