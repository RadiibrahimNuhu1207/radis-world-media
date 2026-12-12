"""Remove old comic page files the site no longer uses, only when the same-size copy is on GitHub."""
import os, urllib.request
BASE = "https://raw.githubusercontent.com/RadiibrahimNuhu1207/radis-world-media/main/comics/originals/"
d = os.path.expanduser("~/radis-world/media/comics/pages")
names = [l.strip() for l in urllib.request.urlopen("https://raw.githubusercontent.com/RadiibrahimNuhu1207/radis-world-media/main/tools/comic_originals.txt") if l.strip()]
freed = 0
for n in (x.decode() for x in names):
    p = os.path.join(d, n)
    if not os.path.isfile(p): continue
    data = urllib.request.urlopen(BASE + n, timeout=60).read()
    if len(data) == os.path.getsize(p):
        freed += len(data); os.remove(p); print("removed", n)
    else:
        print("kept (size differs)", n)
print("freed MB", round(freed / 1e6, 1))
