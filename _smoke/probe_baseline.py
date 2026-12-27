"""Standalone torchvision CIFAR-10 MLP baseline: does plain learning work here?"""
import torch, torch.nn as nn, torch.nn.functional as F, time
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

tf = transforms.Compose([transforms.ToTensor(), transforms.Lambda(lambda x: x.flatten())])
tr = datasets.CIFAR10(root="E:/data/cifar", train=True, download=False, transform=tf)
te = datasets.CIFAR10(root="E:/data/cifar", train=False, download=False, transform=tf)
trl = DataLoader(tr, batch_size=256, shuffle=True, num_workers=0)
tel = DataLoader(te, batch_size=512, num_workers=0)

torch.manual_seed(0)
clf = nn.Sequential(nn.Linear(3072, 128), nn.ReLU(), nn.Linear(128, 10))
opt = torch.optim.Adam(clf.parameters(), lr=1e-3)

def eval_acc():
    clf.eval(); correct = 0
    with torch.no_grad():
        for x, y in tel:
            correct += (clf(x).argmax(-1) == y).sum().item()
    clf.train(); return correct / len(te)

t0 = time.perf_counter()
for ep in range(3):
    for x, y in trl:
        opt.zero_grad(); loss = F.cross_entropy(clf(x), y); loss.backward(); opt.step()
    print(f"epoch {ep+1} train_loss={loss:.3f} test_acc={eval_acc():.3f}  elapsed={time.perf_counter()-t0:.1f}s")
g = [p.grad.abs().mean().item() for p in clf.parameters() if p.grad is not None]
print("grad mean:", [round(v,5) for v in g])
