# Resumable held-out 3-seed campaign for the FALCON / FiLM diffusion manuscript.
# Each task writes its own checkpoint / per-seed CSV; re-running skips finished work.
#
# Usage:
#   pwsh D:\ace\falcon\run_e12_heldout.ps1 -Stage stage1   # Ours train + eval + nocsi eval
#   pwsh D:\ace\falcon\run_e12_heldout.ps1 -Stage stage2   # B1/B2/B3 train + eval
#   pwsh D:\ace\falcon\run_e12_heldout.ps1 -Stage stage3   # B4/B6/B7/B8 eval from Ours ckpt
#   pwsh D:\ace\falcon\run_e12_heldout.ps1 -Stage stage4   # ablations A3/A4/A5 from Ours ckpt
#   pwsh D:\ace\falcon\run_e12_heldout.ps1 -Stage aggregate
param(
    [ValidateSet('stage1', 'stage2', 'stage3', 'stage4', 'aggregate', 'all')]
    [string]$Stage = 'all',
    [int]$Episodes = 200,
    [int]$EvalEpisodes = 20,
    [int]$Slots = 50,
    [string]$Seeds = '42,123,7'
)

$Root = 'C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt'
$PY = 'C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe'
$Out = 'D:\ace\falcon\results\E12_heldout'
$Log = 'D:\ace\falcon\results\logs\E12'
$env:PYTHONPATH = Join-Path $Root 'src'
New-Item -ItemType Directory -Force -Path $Out, $Log | Out-Null
Set-Location $Root

function Log([string]$msg) {
    $line = '{0} {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $msg
    $line | Tee-Object -FilePath (Join-Path $Log 'progress.log') -Append | Out-Host
}

function RunPy([string]$name, [string[]]$pyArgs) {
    Log "START $name"
    $sw = [Diagnostics.Stopwatch]::StartNew()
    & $PY @pyArgs *>> (Join-Path $Log "$name.log")
    $code = $LASTEXITCODE
    $sw.Stop()
    Log ('END {0} code={1} {2:N1}s' -f $name, $code, $sw.Elapsed.TotalSeconds)
    if ($code -ne 0) { Log "FAILED $name (see $Log\$name.log)"; throw "task failed: $name" }
}

function Invoke-Train([string]$method, [string]$seedStr) {
    $mOut = Join-Path $Out $method
    RunPy "train_${method}_s$seedStr" @(
        '-m', 'lawn_semantic.train', '--configs', 'configs', '--method', $method,
        '--episodes', "$Episodes", '--slots', "$Slots",
        '--output', $mOut, '--seeds', $seedStr
    )
}

function Invoke-Eval([string]$method, [string]$seedStr, [string]$mOut, [string[]]$extra) {
    RunPy "eval_${method}_s$seedStr" (@(
        '-m', 'lawn_semantic.evaluate', '--configs', 'configs', '--method', $method,
        '--episodes', "$EvalEpisodes", '--slots', "$Slots",
        '--output', $mOut, '--seeds', $seedStr, '--split', 'test',
        '--export-samples', '5'
    ) + $extra)
}

$seedList = $Seeds.Split(',') | ForEach-Object { $_.Trim() } | Where-Object { $_ }

if ($Stage -in @('stage1', 'all')) {
    $mOut = Join-Path $Out 'Ours'
    foreach ($s in $seedList) {
        if (-not (Test-Path (Join-Path $mOut "seed_$s\checkpoint.pt"))) { Invoke-Train 'Ours' $s }
    }
    foreach ($s in $seedList) {
        if (-not (Test-Path (Join-Path $mOut "Ours_seed$s.csv"))) { Invoke-Eval 'Ours' $s $mOut @() }
        if (-not (Test-Path (Join-Path $mOut "Ours_seed${s}_nocsi_inf.csv"))) {
            RunPy "eval_Ours_nocsi_inf_s$s" @(
                '-m', 'lawn_semantic.evaluate', '--configs', 'configs', '--method', 'Ours',
                '--episodes', "$EvalEpisodes", '--slots', "$Slots",
                '--output', $mOut, '--seeds', $s, '--split', 'test',
                '--drop-csi-inference'
            )
        }
    }
    Log 'stage1 complete'
}

if ($Stage -in @('stage2', 'all')) {
    foreach ($m in @('B1_DeepJSCC', 'B2_SC_VAE', 'B3_GAN_SC')) {
        $mOut = Join-Path $Out $m
        foreach ($s in $seedList) {
            if (-not (Test-Path (Join-Path $mOut "seed_$s\checkpoint.pt"))) { Invoke-Train $m $s }
            if (-not (Test-Path (Join-Path $mOut "${m}_seed$s.csv"))) { Invoke-Eval $m $s $mOut @() }
        }
    }
    Log 'stage2 complete'
}

if ($Stage -in @('stage3', 'all')) {
    foreach ($m in @('B4_DM_DeepJSCC_noCSI', 'B6_Greedy', 'B7_DRL_only', 'B8_MPC_only')) {
        $mOut = Join-Path $Out $m
        foreach ($s in $seedList) {
            if (-not (Test-Path (Join-Path $mOut "${m}_seed$s.csv"))) {
                $ck = Join-Path $Out "Ours\seed_$s\checkpoint.pt"
                if (-not (Test-Path $ck)) { throw "missing Ours checkpoint: $ck" }
                Invoke-Eval $m $s $mOut @('--checkpoint', $ck)
            }
        }
    }
    Log 'stage3 complete'
}

if ($Stage -in @('stage4', 'all')) {
    foreach ($m in @('A3_noSaliency', 'A4_noDataConsistency', 'A5_fixedSteps')) {
        $mOut = Join-Path $Out $m
        foreach ($s in $seedList) {
            if (-not (Test-Path (Join-Path $mOut "${m}_seed$s.csv"))) {
                $ck = Join-Path $Out "Ours\seed_$s\checkpoint.pt"
                if (-not (Test-Path $ck)) { throw "missing Ours checkpoint: $ck" }
                Invoke-Eval $m $s $mOut @('--checkpoint', $ck)
            }
        }
    }
    Log 'stage4 complete'
}

if ($Stage -in @('aggregate', 'all')) {
    RunPy 'aggregate' @((Join-Path $Out 'aggregate_e12.py'))
    Log 'aggregate complete'
}