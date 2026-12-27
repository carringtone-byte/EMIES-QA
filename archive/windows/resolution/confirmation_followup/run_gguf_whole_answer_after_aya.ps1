$ErrorActionPreference='Stop'
$until=[DateTimeOffset]::UtcNow.AddHours(4)
while ([DateTimeOffset]::UtcNow -lt $until) {
 $last='signed_panel_aya_serial_resume\Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl'
 $orig='signed_panel_results\Tiny-Aya-Global-native.m8.cpu.fp32.eps0.002.jsonl'
 if (((Test-Path $last) -and (@(Get-Content $last).Count -eq 16)) -or (@(Get-Content $orig).Count -eq 16)) { break }
 Start-Sleep -Seconds 60
}
if ([DateTimeOffset]::UtcNow -ge $until){throw 'No safe memory window by deadline; do not overlap full Aya CPU FP32 on this host.'}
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
 $proc=Start-Process -FilePath $exe -WorkingDirectory $cpu -WindowStyle Hidden -ArgumentList @('"' + $file + '"','"' + $cpu + '"','"' + $deck + '"','16','2','8') -RedirectStandardOutput $dst -RedirectStandardError $err -PassThru -Wait
 Write-Output "$label whole-answer status=$($proc.ExitCode) sha256=$actual"
}
