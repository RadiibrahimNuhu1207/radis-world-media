"""Run on the server: patch the Thorn comic pages with the new panels (saved beside, nothing switched)."""
import os, sys, json, urllib.request
sys.path.insert(0, os.path.dirname(__file__))
import django
sys.path.insert(0, os.path.expanduser("~/radis-world")); os.environ.setdefault("DJANGO_SETTINGS_MODULE", "radisworld.settings"); django.setup()
from world.models import Comic
from patchpage import patch
BASE = "https://raw.githubusercontent.com/RadiibrahimNuhu1207/radis-world-media/main/work/panels/"
JOBS = json.load(open(os.path.join(os.path.dirname(__file__), "jobs.json")))
os.makedirs("/tmp/panels", exist_ok=True)
out_dir = os.path.expanduser("~/radis-world/media/comics/pages/fix"); os.makedirs(out_dir, exist_ok=True)
done = []
for key, slots in JOBS.items():                       # key like "5-02"
    ep, pg = int(key.split("-")[0]), int(key.split("-")[1])
    c = Comic.objects.get(title__contains=f"Episode {ep}:", title__startswith="The Thorn")
    page = c.pages.all()[pg - 1]
    jobs = []
    out = os.path.join(out_dir, os.path.basename(page.image.name).rsplit(".", 1)[0] + ".jpg")
    if os.path.exists(out) and "--redo" not in sys.argv: done.append(out.split("/media/")[1]); continue
    for s in slots:
        if s == "TBC": continue
        pid = f"F{ep}-{pg:02d}{s}"; local = f"/tmp/panels/{pid}.jpg"
        ok = False
        for _ in range(8):
            try:
                if not os.path.exists(local):
                    r = urllib.request.urlopen(BASE + pid + ".jpg", timeout=60); data = r.read()
                    if len(data) != int(r.headers.get("Content-Length", len(data))): raise IOError("short")
                    open(local, "wb").write(data)
                from PIL import Image as _I; _I.open(local).load()
                if not open(local, "rb").read()[-2:] == b"\xff\xd9": raise IOError("no end")
                ok = True; break
            except Exception:
                if os.path.exists(local): os.remove(local)
        if not ok: jobs = None; break                          # panel not drawn yet: do this page later
        jobs.append((s, local))
    if jobs is None:
        print("wait", key); continue
    out = os.path.join(out_dir, os.path.basename(page.image.name).rsplit(".", 1)[0] + ".jpg")
    patch(page.image.path, out, jobs, tbc="TBC" in slots)
    done.append(out.split("/media/")[1]); print("ok", key, out)
json.dump(done, open(os.path.join(out_dir, "done.json"), "w"))
