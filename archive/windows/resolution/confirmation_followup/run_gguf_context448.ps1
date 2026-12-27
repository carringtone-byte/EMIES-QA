$ErrorActionPreference='Stop'
$r="$env:ACME_MODEL_DIR"
$cpu="$r\cpu";$env:PATH="$cpu;$env:PATH"
$root=(Get-Location).Path
$manifest=@(
  @('Qwen3-4B',(Resolve-Path '..\Qwen3-4B-Q4_K_M.gguf').Path,'embd'),
  @('AfriqueQwen3_5-4B-Instruct-v2',"$r\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf",'model.input_embed')
)
foreach($m in $manifest){
 $label,$file,$embed=$m
 $expected=(Get-Content -LiteralPath "primary_model_panel\$label.runtime.json" -Raw | ConvertFrom-Json).sha256
 $actual=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
 if (!$expected -or $expected -ne $actual) { throw "Checkpoint mismatch $label" }
 $deck=Join-Path $root "gguf_replay_fixtures\$label"
 $exe=Join-Path $root 'gguf_exact_cue_patch.ctx448.exe'
 $dst=Join-Path $root "signed_panel_results\$label.gguf-ctx448-audit.jsonl"
 $err=Join-Path $root "$label.gguf-ctx448-audit.stderr"
 $proc=Start-Process -FilePath $exe -WorkingDirectory $cpu -WindowStyle Hidden -ArgumentList @('"' + $file + '"','"' + $cpu + '"','"' + $deck + '"','16','2','0') -RedirectStandardOutput $dst -RedirectStandardError $err -PassThru -Wait
 Write-Output "$label ctx448 exited $($proc.ExitCode) expected_sha=$actual"
}
