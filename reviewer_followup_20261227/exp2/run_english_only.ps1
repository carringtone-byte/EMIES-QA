# English-only tranche, frozen prospectively. Do not invoke while E1 owns GPU.
param([string]$Phase='both',[int]$Port=18823,[string[]]$Models=@('Qwen3-4B','Tiny-Aya-Global','AfriqueQwen3.5-4B-Instruct-v2'))
Set-StrictMode -Version Latest
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
if(-not (Test-Path -LiteralPath "$PSScriptRoot\english_only\freeze_manifest.json")) { throw 'English-only prospective freeze missing.' }
$weights=@{
'Qwen3-4B'='C:\Users\researcher\Documents\ACME_Q2_Replication\paper3_dec18_reviewer_tests\resolution\Qwen3-4B-Q4_K_M.gguf'
'Tiny-Aya-Global'='C:\Users\researcher\Documents\ACME_Q2_Replication\paper3_dec18_reviewer_tests\resolution\confirmation_followup\panel_weights\Aya.gguf'
'AfriqueQwen3.5-4B-Instruct-v2'='C:\Users\researcher\Documents\GitHub\research_workspace\research\qwen_scope_win\afrique_win\AfriqueQwen3.5-4B-Instruct-v2.Q5_K_M.gguf'
}
foreach($m in $Models) {
 if(-not $weights.ContainsKey($m)) {throw "Unknown model $m"}
 if(-not (Test-Path -LiteralPath $weights[$m])) {throw "Cached weights unavailable: $m"}
 python -u "$PSScriptRoot\run.py" --english-only --model $m --weights $weights[$m] --phase $Phase --language en --split all --port $Port --save-rendered
 if($LASTEXITCODE -ne 0){ throw "English run failed: $m"}
}

