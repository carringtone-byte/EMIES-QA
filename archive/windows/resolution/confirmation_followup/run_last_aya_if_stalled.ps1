$ErrorActionPreference='Stop'
$orig='signed_panel_results\Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl'
$old='signed_panel_aya_serial_resume\Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl'
$alt='signed_panel_aya_stall_retry\Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl'
$until=[DateTimeOffset]::UtcNow.AddMinutes(52)
while ([DateTimeOffset]::UtcNow -lt $until) {
  $n=@(Get-Content -LiteralPath $old).Count
  if ($n -eq 16 -or ((New-TimeSpan -Start (Get-Item -LiteralPath $old).LastWriteTime -End (Get-Date)).TotalMinutes -ge 48)) { break }
  Start-Sleep -Seconds 20
}
if (@(Get-Content -LiteralPath $old).Count -lt 16) {
 if ((New-TimeSpan -Start (Get-Item -LiteralPath $old).LastWriteTime -End (Get-Date)).TotalMinutes -lt 48) {throw 'Aya write still fresh; no duplicate run'}
 New-Item -ItemType Directory -Force 'signed_panel_aya_stall_retry'|Out-Null
 if(!(Test-Path -LiteralPath $alt)){ Copy-Item -LiteralPath $old -Destination $alt }
 $r=(Resolve-Path ..\..\..)
 $g=Join-Path $r '.venv\Scripts\python.exe'
 $aya=Join-Path $r 'models\tiny-aya-global'
 & $g -u signed_panel_replay.py $aya Tiny-Aya-Global-native --device cpu --dtype fp32 --points 8 --checkpoint-grad --threads 4 --out signed_panel_aya_stall_retry
 if($LASTEXITCODE -ne 0){throw 'Stall retry failed; raw outputs kept, do not overlap again'}
}
Start-Sleep -Seconds 120
if (@(Get-ChildItem signed_panel_results -Filter '*.gguf-whole-answer-heldout.jsonl').Count -gt 0){
 Write-Output 'Existing answer probe detected; no second writer started';exit 0
}
if ((Test-Path -LiteralPath $alt) -and @(Get-Content -LiteralPath $alt).Count -eq 16) {
 $p=Join-Path (Get-Location) 'run_gguf_whole_answer_after_aya.ps1'
 $s=[IO.File]::ReadAllText($p).Replace('signed_panel_aya_serial_resume\','signed_panel_aya_stall_retry\')
 $target=Join-Path (Get-Location) 'run_gguf_whole_answer_after_aya_stall.ps1'
 [IO.File]::WriteAllText($target,$s)
 & $target
} elseif (@(Get-Content -LiteralPath $old).Count -eq 16) {
 & .\run_gguf_whole_answer_after_aya.ps1
}
