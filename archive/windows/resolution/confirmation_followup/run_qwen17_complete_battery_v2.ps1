$ErrorActionPreference='Stop'
$g="$HOME\AppData\Local\Programs\Python\Python310\python.exe"
$q="$env:ACME_MODEL_DIR\qwen3_17"
$probe='patch_v2\qwen17_smoke_matchedcut.jsonl'
$end=(Get-Date).AddMinutes(3)
while ((Get-Date)-lt $end) {
 if((Test-Path $probe) -and @(Get-Content $probe).Count -eq 2){break}
 Start-Sleep 5
}
if (!(Test-Path $probe) -or @(Get-Content $probe).Count -ne 2){throw 'Smoke did not finish; avoiding overlapping native work'}
& $g -u native_complete_patch_v2.py $q patch_v2\qwen17_battery_v2.jsonl --nodes 8 --shortlist 8 --k 3 --compute-challenge --decode
if($LASTEXITCODE -ne 0){throw 'Native cue grid failed'}
& $g -u native_complete_patch_v2.py $q patch_v2\qwen17_crossworld_fit.jsonl --deck patch_v2\cross_world_frozen.json --assay cross-world --nodes 8 --shortlist 8 --k 3 --compute-challenge --decode
if($LASTEXITCODE -ne 0){throw 'Cross-world fit grid failed'}
if(Test-Path verify_cross_world_recipient_v2.py){
 & $g -u verify_cross_world_recipient_v2.py $q patch_v2\cross_world_frozen.json patch_v2\qwen17_crossworld_fit.jsonl patch_v2\qwen17_crossworld_validate.jsonl
 if($LASTEXITCODE -ne 0){throw 'Cross-world validation failed'}
}
