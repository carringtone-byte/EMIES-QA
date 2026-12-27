$ErrorActionPreference='Stop'
if (Get-Process -Id 17916 -ErrorAction SilentlyContinue) { Wait-Process -Id 17916 -Timeout 900 }
$r=(Resolve-Path ..\..\..)
$g=Join-Path $r '.venv\Scripts\python.exe'
$aya=Join-Path $r 'models\tiny-aya-global'
& $g -u signed_panel_replay.py $aya Tiny-Aya-Global-native --device cpu --dtype fp32 --points 8 --checkpoint-grad --threads 4
exit $LASTEXITCODE