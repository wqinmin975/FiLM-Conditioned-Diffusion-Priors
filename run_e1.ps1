# E1 main comparison driver (Windows / PowerShell mirror of scripts/run_e1.sh)
# Assumes Ours backbone checkpoint already exists under results/E1/seed_*/.
$ErrorActionPreference = "Stop"
$CODE = "C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt"
$env:PYTHONPATH = "$CODE\src"
$CONF = "$CODE\configs"
$OUT  = "D:\ace\falcon\results\E1"
$LOG  = "D:\ace\falcon\results\logs"
$EPISODES = 200
$SLOTS = 50
$EVAL_EP = 20
$SEEDS = "42,123,7"

# Shared-backbone allocation / receiver variants (reuse Ours checkpoint).
$SHARED = @("B4_DM_DeepJSCC_noCSI","B5_FALCON","B6_Greedy","B7_DRL_only","B8_MPC_only","Ours")
# Dedicated baseline backbones (trained and evaluated per method).
$BASELINE = @("B1_DeepJSCC","B2_SC_VAE","B3_GAN_SC")

foreach ($m in $SHARED) {
    Write-Host "[E1] eval $m"
    py -3.12 -m lawn_semantic.evaluate --configs $CONF --method $m `
        --episodes $EVAL_EP --slots $SLOTS --output $OUT --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E1_eval_$m.log"
}

foreach ($m in $BASELINE) {
    Write-Host "[E1] train $m"
    py -3.12 -m lawn_semantic.train --configs $CONF --method $m `
        --episodes $EPISODES --slots $SLOTS --output "$OUT\$m" --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E1_train_$m.log"
    Write-Host "[E1] eval $m"
    py -3.12 -m lawn_semantic.evaluate --configs $CONF --method $m `
        --episodes $EVAL_EP --slots $SLOTS --output "$OUT\$m" --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E1_eval_$m.log"
}

py -3.12 -m lawn_semantic.plots --results $OUT --figures "$OUT\figures"
py -3.12 -m lawn_semantic.plots_pgf --results $OUT --out "$OUT\pgf"
Write-Host "[E1] done. artifacts in $OUT"
