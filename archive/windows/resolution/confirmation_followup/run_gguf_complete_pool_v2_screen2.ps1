$ErrorActionPreference='Stop'
$r="$env:ACME_MODEL_DIR"
$cpu="$r\cpu";$env:PATH="$cpu;$env:PATH"
$root=(Get-Location).Path
$ms=@(
 @('Qwen3-4B',(Resolve-Path '..\Qwen3-4B-Q4_K_M.gguf').Path),
 @('AfriqueQwen3_5-4B-Instruct-v2',"$r\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf")
)
foreach($m in $ms) {
 $label,$model=$m
 $expected=(Get-Content -LiteralPath "primary_model_panel\$label.runtime.json" -Raw | ConvertFrom-Json).sha256
 $actual=(Get-FileHash -LiteralPath $model -Algorithm SHA256).Hash
 if (!$expected -or $expected -ne $actual){throw 'Pinned checkpoint is inconsistent'}
 $dir=Join-Path $root "gguf_replay_fixtures\$label"
 $exe=Join-Path $root 'gguf_complete_score_pool_v2_verified.exe'
 $out=Join-Path $root "patch_v2\$label.gguf-completepool-screen2.jsonl"
 $log=Join-Path $root "patch_v2\$label.gguf-completepool-screen2.stderr"
 $a=@('"'+$model+'"','"'+$cpu+'"','"'+$dir+'"','0','1','2','2')
 $p=Start-Process -FilePath $exe -WorkingDirectory $cpu -ArgumentList $a -RedirectStandardOutput $out -RedirectStandardError $log -WindowStyle Hidden -Wait -PassThru
 Write-Output "$label exit=$($p.ExitCode)"
}
