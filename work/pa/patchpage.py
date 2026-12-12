"""Replace panels on a comic page but keep its captions and speech bubbles.
usage: python patchpage.py SRC.jpg OUT.jpg SLOT=panel.jpg [SLOT=panel.jpg ...] [--tbc]"""
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageDraw, ImageFont
# panel boxes as fractions of a 600x900 page (same template on every page)
BOX = {"A": (15, 79, 585, 324), "B": (15, 329, 297, 590), "C": (303, 329, 585, 590), "D": (15, 595, 585, 882)}

def labels(m):
    h, w = m.shape; lab = np.zeros((h, w), np.int32); n = 0; comps = []
    for y in range(h):
        for x in range(w):
            if m[y, x] and not lab[y, x]:
                n += 1; st = [(y, x)]; lab[y, x] = n; pts = []
                while st:
                    cy, cx = st.pop(); pts.append((cy, cx))
                    for ny, nx in ((cy+1, cx), (cy-1, cx), (cy, cx+1), (cy, cx-1)):
                        if 0 <= ny < h and 0 <= nx < w and m[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; st.append((ny, nx))
                comps.append(pts)
    return comps

def text_mask(region):
    """caption boxes (cream) and speech bubbles (white): big flat light areas"""
    a = np.asarray(region.convert("RGB")).astype(int); h, w, _ = a.shape
    s = max(1, w // 280); sm = a[::s, ::s]
    r, g, b = sm[..., 0], sm[..., 1], sm[..., 2]
    cream = (r > 225) & (g > 205) & (b > 140) & (r - b > 20) & (r - b < 95)
    white = (r > 228) & (g > 228) & (b > 228)
    keep = np.zeros(sm.shape[:2], bool)
    for m in (cream, white):
        for pts in labels(m):
            if len(pts) < 900 // (s * s) + 20: continue
            ys = np.array([p[0] for p in pts]); xs = np.array([p[1] for p in pts])
            bh, bw = np.ptp(ys) + 1, np.ptp(xs) + 1
            vals = sm[ys, xs]
            if min(bh, bw) < max(6, 30 // s): continue            # thin strips (stray bits), not boxes or bubbles
            if vals.std(axis=0).mean() > 14: continue          # not flat: part of the picture
            if len(pts) / (bh * bw) < 0.38: continue
            keep[ys, xs] = True
            y0, x0 = ys.min(), xs.min()
            if m is cream: keep[y0:y0 + bh, x0:x0 + bw] = True          # caption box: fill the whole box
            else:                                                       # bubble: fill its ellipse
                yy, xx = np.ogrid[:bh, :bw]; e = ((yy - bh / 2 + .5) / (bh / 2)) ** 2 + ((xx - bw / 2 + .5) / (bw / 2)) ** 2 <= 0.92
                keep[y0:y0 + bh, x0:x0 + bw] |= e
    mk = Image.fromarray((keep * 255).astype(np.uint8)).resize((w, h), Image.NEAREST)
    # fill holes (the letters) inside each box/bubble, then grow to take the black outline
    k = max(3, (w // 160) | 1); mk = mk.filter(ImageFilter.MaxFilter(k * 2 + 1)).filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(max(3, (k // 2) | 1)))
    return mk

def cover(img, w, h):
    sc = max(w / img.width, h / img.height); nw, nh = round(img.width * sc), round(img.height * sc)
    img = img.resize((nw, nh), Image.LANCZOS); x, y = (nw - w) // 2, int((nh - h) * 0.35)
    return img.crop((x, y, x + w, y + h))

def patch(src, out, jobs, tbc=False):
    page = Image.open(src).convert("RGB"); W, H = page.size; fx, fy = W / 600, H / 900
    for slot, pth in jobs:
        x0, y0, x1, y1 = BOX[slot]; inset = 3
        bx = (round((x0 + inset) * fx), round((y0 + inset) * fy), round((x1 - inset) * fx), round((y1 - inset) * fy))
        old = page.crop(bx); mk = text_mask(old)
        new = cover(Image.open(pth).convert("RGB"), bx[2] - bx[0], bx[3] - bx[1])
        new.paste(old, (0, 0), mk); page.paste(new, bx[:2])
    if tbc:
        d = ImageDraw.Draw(page); x0, y0, x1, y1 = BOX["D"]
        try: f = ImageFont.truetype("DejaVuSans-Bold.ttf", round(15 * fx))
        except Exception: f = ImageFont.load_default()
        t = "TO BE CONTINUED..."; tw = d.textlength(t, font=f); pad = round(6 * fx)
        bx1, by1 = round((x1 - 8) * fx), round((y1 - 8) * fy)
        box = (bx1 - tw - 2 * pad, by1 - round(22 * fy), bx1, by1)
        d.rectangle(box, fill=(250, 236, 190), outline=(20, 15, 10), width=max(2, round(fx)))
        d.text((box[0] + pad, box[1] + round(4 * fy)), t, fill=(20, 15, 10), font=f)
    page.save(out, quality=90)

if __name__ == "__main__":
    a = sys.argv[1:]; tbc = "--tbc" in a; a = [x for x in a if x != "--tbc"]
    patch(a[0], a[1], [tuple(x.split("=", 1)) for x in a[2:]], tbc)
