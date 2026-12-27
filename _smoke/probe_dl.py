"""DataLoader over our CifarDataset: isolate make_batch vs dataset item."""
import sys, torch, torch.nn as nn, torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.data import CifarDataset

ds = CifarDataset("E:/data/cifar", 3072, train=True, is100=False, seed=0)
dl = DataLoader(ds, batch_size=256, shuffle=True, num_workers=0)
torch.manual_seed(0)
clf = nn.Sequential(nn.Linear(3072, 128), nn.ReLU(), nn.Linear(128, 10))
opt = torch.optim.Adam(clf.parameters(), lr=1e-3)
for ep in range(2):
    for x, y in dl:
        opt.zero_grad(); loss = F.cross_entropy(clf(x), y); loss.backward(); opt.step()
    print(f"epoch {ep+1} loss={loss:.3f} train_acc={(clf(x).argmax(-1)==y).float().mean():.3f}")
