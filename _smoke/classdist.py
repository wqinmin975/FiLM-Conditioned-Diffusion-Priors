import pathlib, collections, numpy as np
root = pathlib.Path(r"E:\data\visdrone\labels\train")
cnt = collections.Counter()
n = 0
for f in root.glob("*.txt"):
    cls = []
    for line in f.read_text(encoding="utf-8").splitlines():
        p = line.split()
        if p:
            cls.append(int(p[0]))
    if cls:
        cnt[int(np.bincount(cls).argmax())] += 1
        n += 1
print("images with labels:", n)
for c in sorted(cnt):
    print(f"class {c}: {cnt[c]} ({cnt[c]/n:.3f})")
