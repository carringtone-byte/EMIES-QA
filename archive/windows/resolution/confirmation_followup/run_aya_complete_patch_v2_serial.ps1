$ErrorActionPreference='Stop'
$deadline=(Get-Date).AddMinutes(40)
$af='patch_v2\AfriqueQwen3_5-4B-Instruct-v2.gguf-completepool-screen2.jsonl'
while((Get-Date)-lt $deadline){
 if((Test-Path -LiteralPath $af) -and (Get-Item -LiteralPath $af).Length -gt 0){break}
 $q='patch_v2\Qwen3-4B.gguf-completepool-screen2.stderr'
 $e='patch_v2\AfriqueQwen3_5-4B-Instruct-v2.gguf-completepool-screen2.stderr'
 if((Test-Path -LiteralPath $e) -and ((Get-Content -LiteralPath $e -Tail 1) -match 'failed|mismatch|map::at')){break}
 Start-Sleep 15
}
$r=(Resolve-Path ..\..\..)
$g=Join-Path $r '.venv\Scripts\python.exe'
$m=Join-Path $r 'models\tiny-aya-global'
& $g -u native_complete_patch_v2.py $m patch_v2\aya_v2_suffix_smoke.jsonl --device cpu --fp32 --threads 4 --suffix-cohere --nodes 2 --shortlist 4 --k 3 --only 'en:0:01:0:0:ledger' --decode
if($LASTEXITCODE -ne 0){throw 'Cohere2 parity or memory gate failed; keep raw logs'}
