"""Inspect actual backends in use and run a direct CIFAR MLP baseline."""
import sys, torch, torch.nn as nn, torch.nn.functional as F
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.config import load_configs
from lawn_semantic.env import LAWNEnv
from lawn_semantic.data import make_batch

cfgs = load_configs(r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\configs")
env = LAWNEnv(cfgs["scenario_uav"], cfgs["channel"], cfgs["diffusion"],
              cfgs["reward"], cfgs["drl"], method="Ours")
img = env.datasets["image"]
print("image class:", type(img).__name__, "len:", len(img))
txt = env.datasets["text"]
print("text  class:", type(txt).__name__, "len:", len(txt))
ts = env.datasets["timeseries"]
print("ts    class:", type(ts).__name__, "len:", len(ts))

# label histogram over 500 samples
import collections
labels = [img[i][1] for i in range(min(500, len(img)))]
print("label hist:", dict(sorted(collections.Counter(labels).items())))
x, y = img[0]
print("img vec: shape", tuple(x.shape), "mean", round(float(x.mean()),3),
      "std", round(float(x.std()),3), "min", round(float(x.min()),3), "max", round(float(x.max()),3), "label", y)

batch = make_batch(256, env.mod_dims, env.num_classes, datasets=env.datasets)
print("batch image shape", tuple(batch["image"].shape), "label", tuple(batch["label"].shape),
      "label hist:", dict(sorted(collections.Counter(batch["label"].tolist()).items())))

# Direct small MLP on flattened CIFAR image, 300 train steps, fixed eval batch.
torch.manual_seed(0)
clf = nn.Sequential(nn.Linear(3072, 128), nn.ReLU(), nn.Linear(128, 10))
opt = torch.optim.Adam(clf.parameters(), lr=1e-3)
for i in range(300):
    b = make_batch(256, env.mod_dims, env.num_classes, datasets=env.datasets)
    opt.zero_grad()
    out = clf(b["image"])
    loss = F.cross_entropy(out, b["label"])
    loss.backward(); opt.step()
    if i % 50 == 0 or i == 299:
        with torch.no_grad():
            acc = (out.argmax(-1) == b["label"]).float().mean()
        print(f"step {i:3d} direct-MLP acc={acc:.3f} loss={loss:.3f}")
