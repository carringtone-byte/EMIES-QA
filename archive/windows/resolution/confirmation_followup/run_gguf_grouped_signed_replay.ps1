$ErrorActionPreference='Stop'
if (Get-Process -Id 28656 -ErrorAction SilentlyContinue) { Wait-Process -Id 28656 -Timeout 7200 }
$r="$env:ACME_MODEL_DIR"
$cpu="$r\afrique_win\cpu"; $env:PATH="$cpu;$env:PATH"
$manifest=@(
  @('Qwen3-4B',(Resolve-Path '..\Qwen3-4B-Q4_K_M.gguf').Path,'embd'),
  @('AfriqueQwen3_5-4B-Instruct-v2',"$r\afrique_win\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf",'model.input_embed')
)
foreach($m in $manifest){
 $label,$file,$embed=$m
 $expected=(Get-Content -LiteralPath "primary_model_panel\$label.runtime.json" -Raw | ConvertFrom-Json).sha256
 $actual=(Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
 if (!$expected -or $expected -ne $actual) { throw "Checkpoint mismatch $label" }
 foreach($p in (4,8)){
  $dst=Join-Path (Get-Location).Path "signed_panel_results\$label.gguf-signed-groups-$p.jsonl"
  $err=Join-Path (Get-Location).Path "$label.gguf-signed-groups-$p.stderr"
  $exe=Join-Path (Get-Location).Path 'gguf_grouped_signed_replay.exe'
  $deck=Join-Path (Get-Location).Path "gguf_replay_fixtures\$label"
  $proc=Start-Process -FilePath $exe -WorkingDirectory $cpu -WindowStyle Hidden -ArgumentList @('"' + $file + '"','"' + $cpu + '"','"' + $deck + '"',"$p",'.01',$embed) -RedirectStandardOutput $dst -RedirectStandardError $err -PassThru -Wait
  Write-Output "$label points=$p exit=$($proc.ExitCode) sha256=$actual"
  if($proc.ExitCode -ne 0){break}
 }
}