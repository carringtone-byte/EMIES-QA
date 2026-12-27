$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$p='patch_v2\aya_v2_suffix_restart_smoke.jsonl'
$log='patch_v2\aya_v2_suffix_restart_smoke.log'
$out='patch_v2\aya_v2_suffix_restart_battery.jsonl'
$deadline=(Get-Date).AddMinutes(55)
while((Get-Date)-lt $deadline){
  if((Test-Path -LiteralPath $log) -and ((Get-Content -LiteralPath $log -Tail 12) -match 'Aya retry Python exit=')){break}
  Start-Sleep 8
}
if(!(Test-Path -LiteralPath $p) -or !(Test-Path -LiteralPath $log)){throw 'No finished Tiny Aya verification yet'}
$exitLine=@(Get-Content -LiteralPath $log -Tail 12 | Where-Object {$_ -match 'Aya retry Python exit='})
if($exitLine.Count -ne 1 -or $exitLine[0] -notmatch 'exit=0\s*$'){throw 'Tiny Aya verification did not exit successfully'}
$rows=@(Get-Content -LiteralPath $p | ConvertFrom-Json)
if($rows.Count -ne 1){throw 'Expected exactly one verified Tiny Aya result'}
$row=$rows[0]
if($row.status -ne 'measured' -or $null -eq $row.fast_suffix_native_candidate_parity_max -or $row.fast_suffix_native_candidate_parity_max -gt 0.02 -or $null -eq $row.full_score_error -or $row.full_score_error -gt 0.02 -or !$row.generation.identity_controls_pass){throw 'Tiny Aya parity or generation identity did not pass; retaining verification output'}
if(Test-Path -LiteralPath $out){throw 'Tiny Aya battery output already exists, no overlap'}
$r=(Resolve-Path ..\..\..)
$g=Join-Path $r '.venv\Scripts\python.exe'
$m=Join-Path $r 'models\tiny-aya-global'
Write-Output 'Tiny Aya verification passed. Starting the frozen checkpoint grid.'
& $g -X faulthandler -u native_complete_patch_aya_v2_restart.py $m $out --device cpu --fp32 --threads 4 --suffix-cohere --nodes 8 --shortlist 8 --k 3 --decode --compute-challenge --trace-phases 2>&1 | Tee-Object -FilePath 'patch_v2\aya_v2_suffix_restart_battery.log'
$code=$LASTEXITCODE
"Aya battery Python exit=$code" | Tee-Object -FilePath 'patch_v2\aya_v2_suffix_restart_battery.log' -Append
exit $code
