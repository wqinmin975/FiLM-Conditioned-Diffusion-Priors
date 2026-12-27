"""Compare our CifarDataset vector against raw torchvision tensor for the same index."""
import sys, torch, numpy as np
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.data import CifarDataset
from torchvision import datasets, transforms

tf = transforms.ToTensor()
raw = datasets.CIFAR10(root="E:/data/cifar", train=True, download=False, transform=tf)
ds = CifarDataset("E:/data/cifar", 3072, train=True, is100=False, seed=0)

for idx in [0, 1, 2]:
    x_raw, y_raw = raw[idx]
    x_ours, y_ours = ds[idx]
    print(f"idx {idx}: label raw={y_raw} ours={y_ours}")
    print(f"  raw  mean={x_raw.mean():.3f} std={x_raw.std():.3f}")
    print(f"  ours mean={x_ours.mean():.3f} std={x_ours.std():.3f}")
    corr = float(np.corrcoef(x_raw.flatten().numpy(), x_ours.numpy())[0, 1])
    print(f"  corr(raw,ours)={corr:.3f}  raw[:5]={x_raw.flatten()[:5].tolist()}  ours[:5]={x_ours[:5].tolist()}")
