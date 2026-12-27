"""Train MLP purely on make_batch images; compare to DataLoader baseline."""
import sys, torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.config import load_configs
from lawn_semantic.env import LAWNEnv
from lawn_semantic.data import make_batch

cfgs = load_configs(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\configs")
env = LAWNEnv(cfgs["scenario_uav"], cfgs["channel"], cfgs["diffusion"],
              cfgs["reward"], cfgs["drl"], method="Ours")

# sanity: check a batch's image vector matches the dataset item at same index
b = make_batch(256, env.mod_dims, env.num_classes, datasets=env.datasets)
print("image shape", tuple(b["image"].shape), "label dtype", b["label"].dtype)
print("image[0] mean", round(float(b["image"][0].mean()),3), "label[0]", int(b["label"][0]))

torch.manual_seed(0)
clf = nn.Sequential(nn.Linear(3072, 128), nn.ReLU(), nn.Linear(128, 10))
opt = torch.optim.Adam(clf.parameters(), lr=1e-3)
for i in range(200):
    b = make_batch(256, env.mod_dims, env.num_classes, datasets=env.datasets)
    opt.zero_grad(); loss = F.cross_entropy(clf(b["image"]), b["label"]); loss.backward(); opt.step()
    if i % 40 == 0 or i == 199:
        with torch.no_grad():
            acc = (clf(b["image"]).argmax(-1) == b["label"]).float().mean()
        print(f"step {i:3d} mb-MLP acc={acc:.3f} loss={loss:.3f}")
