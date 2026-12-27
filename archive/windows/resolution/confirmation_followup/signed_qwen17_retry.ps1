$ErrorActionPreference='Stop'
if (Get-Process -Id 17596 -ErrorAction SilentlyContinue) { Wait-Process -Id 17596 -Timeout 14400 }
$g="$HOME\AppData\Local\Programs\Python\Python310\python.exe"
$q="$env:ACME_MODEL_DIR\qwen3_17"
& $g -u signed_panel_replay.py $q Qwen3-1.7B-native --device cuda --dtype fp16 --eps .015625 --points 32 --threads 2 --limit 4
exit $LASTEXITCODE