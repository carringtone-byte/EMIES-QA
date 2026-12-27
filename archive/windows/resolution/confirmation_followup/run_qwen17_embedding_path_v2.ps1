$ErrorActionPreference='Stop'
$until=(Get-Date).AddMinutes(75)
$last='patch_v2\qwen17_crossworld_validate.jsonl'
while ((Get-Date)-lt $until) {
 if((Test-Path -LiteralPath $last) -and @(Get-Content -LiteralPath $last).Count -eq 8){break}
 Start-Sleep 20
}
if (!(Test-Path -LiteralPath $last) -or @(Get-Content -LiteralPath $last).Count -lt 8){throw 'GPU slot not verified free'}
$g="$HOME\AppData\Local\Programs\Python\Python310\python.exe"
$q="$env:ACME_MODEL_DIR\qwen3_17"
& $g -u native_complete_patch_v2.py $q patch_v2\qwen17_embedding_path_v2.jsonl --nodes 8 --embedding-nodes 8 --shortlist 8 --k 3 --compute-challenge --decode --only 'en:0:01:0:0:ledger' 'en:2:01:0:0:ledger' 'sw:0:01:0:0:ledger'
if($LASTEXITCODE -ne 0){throw 'embedding-path comparison failed'}
