import sys, time
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.config import load_configs
cfgs = load_configs(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\configs")
sc = cfgs["scenario_uav"]
t=time.perf_counter()
from lawn_semantic.data import VisDroneDataset
img=VisDroneDataset(sc["dataset"]["image"]["root"],"train",3072)
print(f"image(visdrone): {time.perf_counter()-t:.1f}s n={len(img)}")

t=time.perf_counter()
from lawn_semantic.data import HfTextDataset
txt=HfTextDataset(sc["dataset"]["text"]["path"],"train",256,"sst2",mode="bow")
print(f"text(sst2 arrow): {time.perf_counter()-t:.1f}s n={len(txt)}")

t=time.perf_counter()
from lawn_semantic.data import UavTelemetryDataset
ts=UavTelemetryDataset(sc["dataset"]["timeseries"]["root"],32,window=32,stride=16,backend="csv_log",split="train")
print(f"ts(csv): {time.perf_counter()-t:.1f}s n={len(ts)}")
