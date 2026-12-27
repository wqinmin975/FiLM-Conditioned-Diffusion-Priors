import sys, time, glob
sys.path.insert(0, r"C:\Users\Administrator\Doubao\chats\2026-12-22\new-chat-3\lawn_semantic_opt\src")
from lawn_semantic.data import _pil_to_vec
from PIL import Image
from pathlib import Path

imgs = sorted(Path("E:/data/visdrone/images/train").glob("*.jpg"))[:100]
t0 = time.perf_counter()
for p in imgs:
    img = Image.open(p)
    v = _pil_to_vec(img, 3072)
dt = time.perf_counter()-t0
print(f"100 decode: {dt:.2f} s  -> {dt/100*1000:.1f} ms/img  est full 6471: {dt/100*6471:.0f} s")
