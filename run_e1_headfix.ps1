# E1 retrain after task-head fix (head on encoder latent z) + class-weighted CE
# + balanced sampling. Mirrors scripts/run_e1.sh.
$ErrorActionPreference = "Stop"
$CODE = "C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt"
$env:PYTHONPATH = "$CODE\src"
$PY  = "C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe"
$CONF = "$CODE\configs"
$OUT  = "D:\ace\falcon\results\E1"
$LOG  = "D:\ace\falcon\results\logs"
$EPISODES = 200
$SLOTS = 50
$EVAL_EP = 20
$SEEDS = "42,123,7"
New-Item -ItemType Directory -Force -Path $OUT, $LOG | Out-Null

# 1. Train the shared cooperative backbone (Ours), seeds -> $OUT/seed_*/checkpoint.pt
Write-Host "[E1] train Ours (shared backbone)"
& $PY -m lawn_semantic.train --configs $CONF --episodes $EPISODES --slots $SLOTS `
    --output $OUT --seeds $SEEDS 2>&1 | Tee-Object -FilePath "$LOG\E1_train_Ours.log"

# 2. Shared-backbone receiver / allocation variants reuse the Ours checkpoint.
$SHARED = @("B4_DM_DeepJSCC_noCSI","B5_FALCON","B6_Greedy","B7_DRL_only","B8_MPC_only","Ours")
foreach ($m in $SHARED) {
    Write-Host "[E1] eval $m"
    & $PY -m lawn_semantic.evaluate --configs $CONF --method $m `
        --episodes $EVAL_EP --slots $SLOTS --output $OUT --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E1_eval_$m.log"
}

# 3. Dedicated baseline backbones (DeepJSCC / SC-VAE / GAN-SC), trained per method.
$BASELINE = @("B1_DeepJSCC","B2_SC_VAE","B3_GAN_SC")
foreach ($m in $BASELINE) {
    Write-Host "[E1] train $m"
    & $PY -m lawn_semantic.train --configs $CONF --method $m `
        --episodes $EPISODES --slots $SLOTS --output "$OUT\$m" --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E1_train_$m.log"
    Write-Host "[E1] eval $m"
    & $PY -m lawn_semantic.evaluate --configs $CONF --method $m `
        --episodes $EVAL_EP --slots $SLOTS --output "$OUT\$m" --seeds $SEEDS `
        2>&1 | Tee-Object -FilePath "$LOG\E1_eval_$m.log"
}

# 4. Plots (PNG + PGF).
& $PY -m lawn_semantic.plots --results $OUT --figures "$OUT\figures"
& $PY -m lawn_semantic.plots_pgf --results $OUT --out "$OUT\pgf"
Write-Host "[E1] done. artifacts in $OUT"
