import sys, time
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.data import VisDroneDataset
t0=time.perf_counter(); ds=VisDroneDataset("E:/data/visdrone","train",3072); t1=time.perf_counter()
print(f"preload train: {t1-t0:.1f} s  n={len(ds)}  X={tuple(ds._X.shape)}")
