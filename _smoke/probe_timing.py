"""Per-step timing probe: exclude env construction, time train/eval steps."""
import time, statistics, sys
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.config import load_configs
from lawn_semantic.env import LAWNEnv

cfgs = load_configs(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\configs")
t0 = time.perf_counter()
env = LAWNEnv(cfgs["scenario_uav"], cfgs["channel"], cfgs["diffusion"], cfgs["reward"], cfgs["drl"], method="Ours")
t1 = time.perf_counter()
print(f"env build: {t1-t0:.2f} s")

# train steps
times = []
state = env.reset()
for i in range(20):
    a = env.policy.act(state, env.budget_vec)
    t = time.perf_counter()
    state, r, m, _ = env.step(a)
    times.append(time.perf_counter()-t)
print(f"train step: mean={statistics.mean(times)*1000:.2f} ms  p90={sorted(times)[18]*1000:.2f} ms")

# eval steps (train=False)
times = []
for i in range(20):
    t = time.perf_counter()
    _, _, m, _ = env.step(snr_db=10.0, train=False)
    times.append(time.perf_counter()-t)
print(f"eval  step: mean={statistics.mean(times)*1000:.2f} ms  p90={sorted(times)[18]*1000:.2f} ms")
print("metrics keys:", list(m.keys()))
