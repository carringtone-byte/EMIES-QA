param(
 [int]$Start=0,[int]$Count=1,[string]$Cuts='18',[int]$Threads=2,[switch]$Seeded,[ValidateSet('whole','both')][string]$Mode='both'
)
$ErrorActionPreference='Stop'
$root=Split-Path -Parent $MyInvocation.MyCommand.Path
$r="$HOME\Documents\GitHub\research_workspace\research\qwen_scope_win\afrique_win"
$cpu="$r\cpu";$env:PATH="$cpu;$env:PATH"
$model="$HOME\Documents\ACME_Q2_Replication\paper3_dec18_reviewer_tests\resolution\Qwen3-4B-Q4_K_M.gguf"
$expected='7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5'
$actual=(Get-FileHash -LiteralPath $model -Algorithm SHA256).Hash.ToLower()
if($actual -ne $expected){throw 'Pinned Qwen GGUF digest mismatch'}
$exe=Join-Path $root 'gguf_reciprocal_complete_diagnostic.exe'
$fixture=Join-Path $root 'frozen_quantized_pairs.json'
$tag=("start{0}_count{1}_cuts{2}_{3}_seed{4}" -f $Start,$Count,$Cuts.Replace(',','-'),$Mode,[int]$Seeded.IsPresent)
$out=Join-Path $root "$tag.jsonl";$log=Join-Path $root "$tag.stderr"
if(Test-Path $out){throw "Existing run output $out; choose distinct start/count/cuts or preserve and resume manually"}
$version=& "$cpu\llama-server.exe" --version 2>&1 | Out-String
$runtime=@{model=$model;sha256=$actual;fixture_sha256=(Get-FileHash -LiteralPath $fixture -Algorithm SHA256).Hash.ToLower();exe_sha256=(Get-FileHash -LiteralPath $exe -Algorithm SHA256).Hash.ToLower();source_sha256=(Get-FileHash -LiteralPath "$root\gguf_reciprocal_complete_diagnostic.cpp" -Algorithm SHA256).Hash.ToLower();cpu_dll_sha256=(Get-FileHash "$cpu\llama.dll" -Algorithm SHA256).Hash.ToLower();version=$version;threads=$Threads;n_gpu_layers=0;start=$Start;count=$Count;cuts=$Cuts;seeded=$Seeded.IsPresent;mode=$Mode;status='launching_separate_quantized_CPU_diagnostic'}
$runtime | ConvertTo-Json | Set-Content -LiteralPath "$root\$tag.runtime.json" -Encoding utf8
$args0=@('"' + $model + '"','"' + $cpu + '"','"' + $fixture + '"',"$Start","$Count",$Cuts,"$Threads","$([int]$Seeded.IsPresent)",$Mode)
$p=Start-Process -FilePath $exe -WorkingDirectory $cpu -ArgumentList $args0 -RedirectStandardOutput $out -RedirectStandardError $log -WindowStyle Hidden -PassThru
try {$p.PriorityClass = [System.Diagnostics.ProcessPriorityClass]::BelowNormal} catch {Write-Warning "Could not set diagnostic priority"}
$p.Id | Set-Content -LiteralPath "$root\$tag.pid"
Write-Output "Started separately labeled CPU diagnostic PID $($p.Id); $out; no GPU layers."


