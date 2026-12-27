# E7: train on the 70% train subset, evaluate on the held-out 15% test subset.
# Preliminary single-seed run; the full multi-seed campaign follows after the
# allocator forward-path wiring (see Sec. VII item 2 of the manuscript).
$ErrorActionPreference = "Stop"
$CODE = "C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt"
$env:PYTHONPATH = "$CODE\src"
$PY  = "C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe"
$CONF = "$CODE\configs"
$OUT  = "D:\ace\falcon\results\E7"
$LOG  = "D:\ace\falcon\results\logs"
$EPISODES = 24
$SLOTS = 20
$EVAL_EP = 10
$SEED = "42"
New-Item -ItemType Directory -Force -Path $OUT, $LOG | Out-Null

Write-Host "[E7] train Ours on train subset"
& $PY -m lawn_semantic.train --configs $CONF --episodes $EPISODES --slots $SLOTS `
    --output $OUT --seeds $SEED 2>&1 | Tee-Object -FilePath "$LOG\E7_train_Ours.log"

Write-Host "[E7] evaluate on held-out test subset"
& $PY -m lawn_semantic.evaluate --configs $CONF --method Ours `
    --episodes $EVAL_EP --slots $SLOTS --output $OUT --seeds $SEED --split test `
    2>&1 | Tee-Object -FilePath "$LOG\E7_eval_Ours_test.log"

Write-Host "[E7] done. artifacts in $OUT"
