# E9: real-data short validation AFTER the split-shadowing fix.
# Train on the internal 70% train slice, evaluate on the disjoint 15% test slice.
# Backends: VisDrone image / SST-2 text / UAV telemetry timeseries.
$ErrorActionPreference = "Stop"
$CODE = "C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt"
$env:PYTHONPATH = "$CODE\src"
$PY  = "C:\Users\Administrator\AppData\Local\Programs\Python\Python312\python.exe"
$CONF = "$CODE\configs"
$OUT  = "D:\ace\falcon\results\E9"
$LOG  = "D:\ace\falcon\results\logs"
$EPISODES = 12
$SLOTS = 15
$EVAL_EP = 8
$SEED = "42"
New-Item -ItemType Directory -Force -Path $OUT, $LOG | Out-Null

Write-Host "[E9] train Ours on real train slice"
& $PY -m lawn_semantic.train --configs $CONF --episodes $EPISODES --slots $SLOTS `
    --output $OUT --seeds $SEED 2>&1 | Tee-Object -FilePath "$LOG\E9_train_Ours.log"

Write-Host "[E9] evaluate on disjoint held-out test slice"
& $PY -m lawn_semantic.evaluate --configs $CONF --method Ours `
    --episodes $EVAL_EP --slots $SLOTS --output $OUT --seeds $SEED --split test `
    2>&1 | Tee-Object -FilePath "$LOG\E9_eval_Ours_test.log"

Write-Host "[E9] done. artifacts in $OUT"
