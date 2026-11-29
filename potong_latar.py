#!/usr/bin/env python3
"""Hapus latar (putih / kotak-kotak / hijau) dari objek JPG jadi PNG transparan.
Pakai: python3 potong_latar.py   (baca objek_asli/*.jpg, tulis aset/objek/obj-*.png)"""
import cv2, numpy as np, glob, os

# (V minimum, S maksimum) untuk piksel "mirip latar"; seed tambahan untuk area tertutup (lensa)
CFG = {
 "kaca-pembesar": dict(v=190, s=40, disk=(256, 251, 200)),
 "uang": dict(v=205, s=28),
 "kardus": dict(v=205, s=28),
 "jam": dict(v=247, s=14),
 "buku": dict(v=215, s=22),
 "bohlam": dict(v=238, s=22, minfrac=0.3),
 "kunci": dict(v=205, s=28, seeds=[(165, 85)]),
 "target": dict(v=205, s=28),
 "tangga": dict(v=250, s=10),
 "toko": dict(green=True),
}

def border_components(cand):
    n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=4)
    edge = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    return np.isin(lab, list(edge))

for f in sorted(glob.glob("objek_asli/*")):
    name = os.path.splitext(os.path.basename(f))[0]
    c = CFG[name]
    bgr = cv2.imread(f)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, w = bgr.shape[:2]
    if c.get("green"):
        corner = np.median(np.concatenate([bgr[:8, :8].reshape(-1, 3), bgr[:8, -8:].reshape(-1, 3)]), axis=0)
        dist = np.linalg.norm(bgr.astype(float) - corner, axis=2)
        cand = dist < 55
    else:
        cand = (hsv[..., 2] >= c["v"]) & (hsv[..., 1] <= c["s"])
    bg = border_components(cand)
    lens = np.zeros((h, w), bool)
    for sx, sy in c.get("seeds", []):
        n, lab = cv2.connectedComponents(cand.astype(np.uint8), connectivity=4)
        win = np.argwhere(cand[max(sy-20,0):sy+20, max(sx-20,0):sx+20])
        if len(win):
            yy, xx = win[len(win)//2]; yy += max(sy-20,0); xx += max(sx-20,0)
            lens |= lab == lab[yy, xx]
    fg = ~(bg | lens)
    # buang serpihan kecil, tutup lubang kecil
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg.astype(np.uint8), connectivity=8)
    big = st[1:, cv2.CC_STAT_AREA].max()
    keep = [i + 1 for i, a in enumerate(st[1:, cv2.CC_STAT_AREA]) if a > c.get('minfrac', 0.03) * big]
    fg = np.isin(lab, keep)
    fg = cv2.morphologyEx(fg.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    fg = cv2.erode(fg, np.ones((3, 3), np.uint8), iterations=1)
    alpha = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 1.1)
    alpha = np.clip((alpha - 0.2) / 0.6, 0, 1)
    a8 = (alpha * 255).astype(np.uint8)
    rgba = cv2.cvtColor(bgr, cv2.COLOR_BGR2BGRA); rgba[..., 3] = a8
    if c.get("disk"):   # lensa: seluruh isi lingkaran jadi kaca bening, pantulan tetap terlihat
        cx0, cy0, r0 = c["disk"]
        yy, xx = np.ogrid[:h, :w]
        inside = (xx - cx0) ** 2 + (yy - cy0) ** 2 < r0 ** 2
        refl = inside & (hsv[..., 2] > 232) & (hsv[..., 1] < 25)
        rgba[inside] = (255, 255, 255, 36)
        rgba[refl, :3] = 255; rgba[refl, 3] = 150
    ys, xs = np.where(rgba[..., 3] > 8)
    pad = 12
    y0, y1, x0, x1 = max(ys.min() - pad, 0), min(ys.max() + pad, h), max(xs.min() - pad, 0), min(xs.max() + pad, w)
    out = rgba[y0:y1, x0:x1]
    s = 900 / max(out.shape[:2])
    if s < 1: out = cv2.resize(out, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    cv2.imwrite(f"aset/objek/obj-{name}.png", out)
    print(name, out.shape[1], "x", out.shape[0])
