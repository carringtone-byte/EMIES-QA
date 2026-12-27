$ErrorActionPreference='Stop'
$r=(Resolve-Path ..\..\..); $g=Join-Path $r '.venv\Scripts\python.exe'; $m=Join-Path $r 'models\tiny-aya-global'
$original='patch_v2\aya_v2_suffix_restart_battery.jsonl'
$dest='patch_v2\aya_v2_durable_recovery.jsonl'
$log='patch_v2\aya_v2_durable_recovery.log'
$ids=@('en:3:01:0:0:ledger','en:3:11:0:0:ledger')
foreach($f in 0..3){foreach($w in @('01','11')){$ids+=("sw:{0}:{1}:0:0:ledger" -f $f,$w)}}
if(@(Get-Content -LiteralPath $original|ConvertFrom-Json).Count -ne 6){throw 'Original count changed'}
if((Get-FileHash native_complete_patch_aya_v2_restart.py).Hash -ne '5f8c2b62eee4e8a8b732f28eea2987f5cab1beeb93c3e7622c20db917ed48c84'){throw 'Original runner changed'}
if((Get-FileHash native_complete_patch_aya_v2_durable.py).Hash -ne '1b83ddf5d46fb18e37be01d73c1e0f318c77b149939d780a830d9632bbd6ae67'){throw 'Durable runner changed'}
$env:PYTHONFAULTHANDLER='1'
$env:HF_HUB_OFFLINE='1'
$env:TRANSFORMERS_OFFLINE='1'
$prev=$null
$stale=0
for($attempt=1;$attempt -le 12;$attempt++){
 "Durable continuation attempt $attempt $(Get-Date -Format o)" | Tee-Object -FilePath $log -Append
 & $g -X faulthandler -u native_complete_patch_aya_v2_durable.py $m $dest --device cpu --fp32 --threads 4 --suffix-cohere --nodes 8 --shortlist 8 --k 3 --decode --compute-challenge --trace-phases --only $ids 2>&1 | Tee-Object -FilePath $log -Append
 $c=$LASTEXITCODE
 "Durable Aya exit=$c" | Tee-Object -FilePath $log -Append
 if($c -eq 0){
   $rows=@(Get-Content -LiteralPath $original|ConvertFrom-Json)+@(Get-Content -LiteralPath $dest|ConvertFrom-Json)
   if($rows.Count -eq 16 -and ($rows.id|Sort-Object -Unique).Count -eq 16){"Durable Aya union completed $(Get-Date -Format o)" | Tee-Object -FilePath $log -Append;exit 0}
   throw 'Successful exit but union incomplete'
 }
 if($c -ne -1073741819){throw "Unexpected exit $c"}
 $db='patch_v2\aya_v2_durable_recovery.candidate_cache.sqlite'
 $cur=if(Test-Path -LiteralPath $db){(Get-Item -LiteralPath $db).LastWriteTimeUtc.Ticks}else{0}
 if($cur -eq $prev){$stale++} else {$stale=0}
 $prev=$cur
 if($stale -ge 2){throw 'Repeated same crash without committed candidate progress'}
 Start-Sleep -Seconds 10
}
throw 'Bounded retry limit reached'

