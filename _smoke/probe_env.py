import sys, time
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
t=time.perf_counter()
from lawn_semantic.config import load_configs
from lawn_semantic.env import LAWNEnv
cfgs = load_configs(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\configs")
print(f"import config: {time.perf_counter()-t:.1f}s")
t=time.perf_counter()
env=LAWNEnv(cfgs["scenario_uav"], cfgs["channel"], cfgs["diffusion"], cfgs["reward"], cfgs["drl"], method="Ours")
print(f"env build: {time.perf_counter()-t:.1f}s")
