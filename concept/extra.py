"""More pieces from the concept: meal icons, faces, portions, poses. Run after scene.py."""
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).parent; A = H.parent / "app/art"
def im(n): return Image.open(H / f"{n}.jpg").convert("RGB")
def box(n, name, x0, y0, x1, y1, up=2):
    c = im(n).crop((x0, y0, x1, y1)); c.resize((c.width * up, c.height * up), Image.LANCZOS).save(A / f"{name}.webp", quality=86)
def key(n, name, cx, cy, r=15, thr=26):
    """icon on a dark button: transparent where it matches the button colour"""
    c = np.array(im(n).crop((cx - r, cy - r, cx + r, cy + r)).resize((r * 6, r * 6), Image.LANCZOS)).astype(float)
    e = np.concatenate([c[:3].reshape(-1, 3), c[-3:].reshape(-1, 3), c[:, :3].reshape(-1, 3), c[:, -3:].reshape(-1, 3)]); bg = np.median(e, 0)
    a = np.clip((np.abs(c - bg).max(2) - thr) / 40, 0, 1) * 255
    Image.fromarray(np.dstack([c, a]).astype("uint8"), "RGBA").save(A / f"{name}.webp", quality=90)
for k, x in zip(("breakfast", "lunch", "dinner", "snack"), (92, 231, 351, 469)): key(5, "t_" + k, x, 251)
for k, x in zip(("vtired", "tired", "neutral", "good", "great"), (95, 222, 339, 465, 580)): key(5, "m_" + k + "_f", x, 778)
for k, x in zip(("s", "m", "l", "xl"), (91, 243, 407, 566)): key(4, "bowl_" + k, x, 741, 29, 18)
box(5, "boy_eat", 377, 73, 529, 217); box(9, "boy_up", 50, 940, 150, 1016, 3); box(15, "boy_tip", 565, 938, 665, 1028, 3)
