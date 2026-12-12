"""Run on the server: switch the Thorn comic pages to the fixed copies, and drop Ep9 pages 6-9 (they repeat Ep10)."""
import os, sys, json
sys.path.insert(0, os.path.expanduser("~/radis-world")); os.environ.setdefault("DJANGO_SETTINGS_MODULE", "radisworld.settings")
import django; django.setup()
from world.models import Comic
JOBS = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "jobs.json")))
fixdir = os.path.expanduser("~/radis-world/media/comics/pages/fix")
for key in JOBS:
    ep, pg = map(int, key.split("-"))
    c = Comic.objects.get(title__contains=f"Episode {ep}:", title__startswith="The Thorn")
    p = list(c.pages.all())[pg - 1]
    name = "comics/pages/fix/" + os.path.basename(p.image.name).rsplit(".", 1)[0] + ".jpg"
    if p.image.name == name: print("same", key); continue
    assert os.path.exists(os.path.join(fixdir, os.path.basename(name))), name
    p.image.name = name; p.image_url = ""; p.save(update_fields=["image", "image_url"]); print("live", key, name)
c9 = Comic.objects.get(title__contains="Episode 9:", title__startswith="The Thorn")
pages = list(c9.pages.all())
if len(pages) > 5:
    for p in pages[5:]: print("remove ep9 page", p.order, p.image.name or p.image_url); p.delete()
print("ep9 pages now", c9.pages.count())
