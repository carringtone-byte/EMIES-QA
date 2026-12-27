$ErrorActionPreference='Stop'
$r="$env:ACME_MODEL_DIR"
$cpu="$r\afrique_win\cpu"; $env:PATH="$cpu;$env:PATH"
$manifest=@(
  @('Qwen3-4B',(Resolve-Path '..\Qwen3-4B-Q4_K_M.gguf').Path),
  @('AfriqueQwen3_5-4B-Instruct-v2',"$r\afrique_win\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf")
)
foreach($m in $manifest){
 $label,$file=$m
 $expected=(Get-Content -LiteralPath "primary_model_panel\$label.runtime.json" -Raw | ConvertFrom-Json).sha256
 $actual=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
 if (!$expected -or $expected -ne $actual) { throw "Checkpoint mismatch $label" }
 $dst=Join-Path (Get-Location).Path "signed_panel_results\$label.gguf-midcut-tail.jsonl"
 $err=Join-Path (Get-Location).Path "$label.gguf-midcut-tail.stderr"
 $exe=Join-Path (Get-Location).Path 'gguf_exact_cue_patch_full.exe'
 $deck=Join-Path (Get-Location).Path "gguf_replay_fixtures\$label"
 $proc=Start-Process -FilePath $exe -WorkingDirectory $cpu -WindowStyle Hidden -ArgumentList @('"' + $file + '"','"' + $cpu + '"','"' + $deck + '"','16','2','4') -RedirectStandardOutput $dst -RedirectStandardError $err -PassThru -Wait
 Write-Output "$label exit=$($proc.ExitCode) sha256=$actual"
}