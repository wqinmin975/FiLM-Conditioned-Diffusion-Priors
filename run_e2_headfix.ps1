# E2 ablation evaluation (head-fixed code). Reuses the E1-trained Ours
# backbone checkpoints copied into $OUT/seed_*/; only receiver/allocation
# flags are toggled per variant at eval time.
$ErrorActionPreference = "Stop"
$CODE = "C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt"
$env:PYTHONPATH = "$CODE\src"
$PY  = "C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe"
$CONF = "$CODE\configs"
$OUT  = "D:\ace\falcon\results\E2"
$LOG  = "D:\ace\falcon\results\logs"
$EVAL_EP = 20
$SLOTS = 50
$SEEDS = "42,123,7"
New-Item -ItemType Directory -Force -Path $OUT, $LOG | Out-Null

$VARIANTS = @(
    "A1_noCSI", "A2_noMPC", "A3_noSaliency", "A4_noDataConsistency",
    "A5_fixedSteps", "A6_rewardWeight", "A7_missText", "Ours"
)

foreach ($v in $VARIANTS) {
    Write-Host "[E2] eval $v"
    & $PY -m lawn_semantic.evaluate --configs $CONF --method $v `
        --episodes $EVAL_EP --slots $SLOTS --output $OUT --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E2_eval_$v.log"
}

& $PY -m lawn_semantic.plots --results $OUT --figures "$OUT\figures"
& $PY -m lawn_semantic.plots_pgf --results $OUT --out "$OUT\pgf"
Write-Host "[E2] done. artifacts in $OUT"
