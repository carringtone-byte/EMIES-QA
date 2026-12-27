$ErrorActionPreference='Stop'
$until=[DateTimeOffset]::UtcNow.AddHours(16)
$orig='patch_v2\aya_v2_suffix_restart_battery.jsonl'
$aya='patch_v2\aya_v2_durable_recovery.jsonl'
$log='patch_v2\aya_v2_durable_recovery.log'
while ([DateTimeOffset]::UtcNow -lt $until) {
  if((Test-Path -LiteralPath $orig) -and (Test-Path -LiteralPath $aya) -and (Test-Path -LiteralPath $log)){
    $rows=@(Get-Content -LiteralPath $orig|ConvertFrom-Json)+@(Get-Content -LiteralPath $aya|ConvertFrom-Json)
    $done=@(Get-Content -LiteralPath $log -Tail 4|Where-Object {$_ -match 'Durable Aya union completed'})
    if($rows.Count -eq 16 -and ($rows.id|Sort-Object -Unique).Count -eq 16 -and $done.Count -eq 1){break}
  }
  Start-Sleep -Seconds 60
}
if([DateTimeOffset]::UtcNow -ge $until){throw 'No confirmed Aya union completion within 16 hours'}
Write-Output "Aya v2 completed; executing pinned quantized generation probes."
$r="$env:ACME_MODEL_DIR"
$cpu="$r\cpu";$env:PATH="$cpu;$env:PATH"
$root=(Get-Location).Path
$manifest=@(
  @('Qwen3-4B',(Resolve-Path '..\Qwen3-4B-Q4_K_M.gguf').Path),
  @('AfriqueQwen3_5-4B-Instruct-v2',"$r\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf")
)
foreach($m in $manifest) {
 $label,$file=$m
 $expected=(Get-Content -LiteralPath "primary_model_panel\$label.runtime.json" -Raw | ConvertFrom-Json).sha256
 $actual=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
 if (!$expected -or $expected -ne $actual) { throw "Checkpoint mismatch $label" }
 $deck=Join-Path $root "gguf_replay_fixtures\$label"
 $exe=Join-Path $root 'gguf_exact_cue_decode_probe.exe'
 $dst=Join-Path $root "signed_panel_results\$label.gguf-whole-answer-heldout.jsonl"
 $err=Join-Path $root "$label.gguf-whole-answer-heldout.stderr"
 if((Test-Path -LiteralPath $dst) -or (Test-Path -LiteralPath $err)){throw "Existing quantized probe output, check before resume: $label"}
 $proc=Start-Process -FilePath $exe -WorkingDirectory $cpu -WindowStyle Hidden -ArgumentList @('"' + $file + '"','"' + $cpu + '"','"' + $deck + '"','16','2','8') -RedirectStandardOutput $dst -RedirectStandardError $err -PassThru -Wait
 Write-Output "$label whole-answer status=$($proc.ExitCode) sha256=$actual"
 if($proc.ExitCode -ne 0){throw "Whole-answer probe failed: $label"}
}


