$ErrorActionPreference='Stop'
$until=[DateTimeOffset]::UtcNow.AddMinutes(58)
while ([DateTimeOffset]::UtcNow -lt $until) {
 $last='signed_panel_results\AfriqueQwen3_5-4B-Instruct-v2.gguf-midcut-repair.jsonl'
 if ((Test-Path $last) -and (@(Get-Content $last).Count -ge 2)) { break }
 Start-Sleep -Seconds 30
}
$main='signed_panel_results\Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl'
if (@(Get-Content $main).Count -eq 16){Write-Output 'Aya complete; not restarting'; exit 0}
if ((New-TimeSpan -Start (Get-Item $main).LastWriteTime -End (Get-Date)).TotalMinutes -lt 45) {throw 'Aya may already be running; not starting a concurrent writer'}
$r=(Resolve-Path ..\..\..)
$g=Join-Path $r '.venv\Scripts\python.exe'
$aya=Join-Path $r 'models\tiny-aya-global'
New-Item -ItemType Directory -Force 'signed_panel_aya_serial_resume' | Out-Null
$stash=Join-Path 'signed_panel_aya_serial_resume' (Split-Path -Leaf $main)
if(!(Test-Path $stash)){Copy-Item -LiteralPath $main -Destination $stash}
& $g -u signed_panel_replay.py $aya Tiny-Aya-Global-native --device cpu --dtype fp32 --points 8 --checkpoint-grad --threads 4 --out signed_panel_aya_serial_resume
if($LASTEXITCODE -ne 0){throw 'Aya serial retry failed'}
