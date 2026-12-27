$ErrorActionPreference='Stop'
$until=[DateTimeOffset]::UtcNow.AddMinutes(45)
while ([DateTimeOffset]::UtcNow -lt $until) {
 $last='signed_panel_results\AfriqueQwen3_5-4B-Instruct-v2.gguf-signed-groups-8.jsonl'
 if ((Test-Path $last) -and ((Get-Content $last -Tail 1) -match '"type":"summary"')) {break}
 Start-Sleep -Seconds 30
}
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
 $deck=Join-Path $root "gguf_replay_fixtures_repairs\$label"
 $exe=Join-Path $root 'gguf_exact_cue_patch_full.exe'
 $dst=Join-Path $root "signed_panel_results\$label.gguf-midcut-repair.jsonl"
 $err=Join-Path $root "$label.gguf-midcut-repair.stderr"
 $proc=Start-Process -FilePath $exe -WorkingDirectory $cpu -WindowStyle Hidden -ArgumentList @('"' + $file + '"','"' + $cpu + '"','"' + $deck + '"','16','2','0') -RedirectStandardOutput $dst -RedirectStandardError $err -PassThru -Wait
 Write-Output "$label repair exit=$($proc.ExitCode) sha256=$actual"
}
