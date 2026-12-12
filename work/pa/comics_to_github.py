"""Point server-hosted comic pages at their GitHub copies and remove the server files (only when sizes match)."""
import os, sys, urllib.request
sys.path.insert(0, os.path.expanduser("~/radis-world")); os.environ.setdefault("DJANGO_SETTINGS_MODULE", "radisworld.settings")
import django; django.setup()
from django.conf import settings
from world.models import ComicPage
RAW = "https://raw.githubusercontent.com/RadiibrahimNuhu1207/radis-world-media/main/"
PAGES = "https://radiibrahimnuhu1207.github.io/radis-world-media/"
freed = 0
for p in ComicPage.objects.exclude(image="").filter(image_url=""):
    rel = p.image.name[len("comics/pages/"):]
    path = os.path.join(settings.MEDIA_ROOT, p.image.name)
    try:
        orig = urllib.request.urlopen(RAW + "comics/thorn/server/" + rel, timeout=60).read()
        web = urllib.request.urlopen(RAW + "comics-web/thorn/server/" + rel, timeout=60).read()
    except Exception as e:
        print("skip (not on GitHub)", rel, e); continue
    if not os.path.exists(path) or len(orig) != os.path.getsize(path) or len(web) < 10000:
        print("skip (size check)", rel); continue
    p.image_url = PAGES + "comics/thorn/server/" + rel; p.image = ""; p.save(update_fields=["image_url", "image"])
    freed += len(orig); os.remove(path)
    th = os.path.join(settings.MEDIA_ROOT, "thumbs", "1100", "comics", "pages", rel)
    if os.path.exists(th): freed += os.path.getsize(th); os.remove(th)
    print("moved", rel)
print("freed MB", round(freed / 1e6, 1), "| left on server:", ComicPage.objects.exclude(image="").filter(image_url="").count())
