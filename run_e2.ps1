# E2 ablation driver (Windows / PowerShell mirror of scripts/run_e2.sh)
$ErrorActionPreference = "Stop"
$CODE = "C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt"
$env:PYTHONPATH = "$CODE\src"
$CONF = "$CODE\configs"
$OUT  = "D:\ace\falcon\results\E2"
$LOG  = "D:\ace\falcon\results\logs"
$EPISODES = 200
$SLOTS = 50
$EVAL_EP = 20
$SEEDS = "42,123,7"

$VARIANTS = @("A1_noCSI","A2_noMPC","A3_noSaliency","A4_noDataConsistency",
              "A5_fixedSteps","A6_rewardWeight","A7_missText","Ours")

# Full-method backbone (trained once into $OUT).
py -3.12 -m lawn_semantic.train --configs $CONF --episodes $EPISODES `
    --slots $SLOTS --output $OUT --seeds $SEEDS `
    2>&1 | Tee-Object -FilePath "$LOG\E2_train_Ours.log"

foreach ($v in $VARIANTS) {
    Write-Host "[E2] eval $v"
    py -3.12 -m lawn_semantic.evaluate --configs $CONF --method $v `
        --episodes $EVAL_EP --slots $SLOTS --output $OUT --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E2_eval_$v.log"
}

py -3.12 -m lawn_semantic.plots --results $OUT --figures "$OUT\figures"
py -3.12 -m lawn_semantic.plots_pgf --results $OUT --out "$OUT\pgf"
Write-Host "[E2] done. artifacts in $OUT"
