"""Which version the Microsoft Store's pictures show, and whether a package may go without new ones.

docs/STORE_LISTING.md asks that the listing's pictures be retaken on every
version released. Until 2026-12-25 nothing held that: on that day the phone's
1.3.2 reached Google Play's review with pictures of 0.15.2, showing menus
1.2.0 had replaced, and this app's own were checked only when the owner was
already in Partner Center (the same as 1.1.0's, by luck: nothing in them had
changed). Whether a version changed what the screens show is the judgement
that failed, so it is not asked: the pictures are taken on every version and
compared with the set the Store was given last, so the owner uploads only
what changed (her choice, 2026-12-25).

    py tools/msix/store_pictures.py <shots>   the set retaken, into dist/store

The `store` scene of tools/doc_screenshots.py writes down the version it
photographed and each picture's SHA-256 (store_pictures.json, beside the
pictures). This puts the set into dist/store/, where Partner Center's
uploads are taken from, after comparing it with the set already there: it
names the pictures that changed, the ones to upload, and draws each beside
its old self in dist/store-changed/, so a date worked out from the day the
picture was taken can be told from a changed screen. The set it replaces
stays in dist/store-previous/. build_msix.py packs nothing with the Store's
identity while dist/store holds pictures of another version.

Pixels are compared, a few left out at the frame: the window's rounded
corners take the colour of whatever is behind them, and on 2026-12-25 every
picture differed from the last set by eight such pixels and nothing else.
"""
import datetime
import hashlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
STORE = os.path.join(ROOT, "dist", "store")
PREVIOUS = os.path.join(ROOT, "dist", "store-previous")
CHANGED = os.path.join(ROOT, "dist", "store-changed")
STAMP = "store_pictures.json"
# Pixels left out at each edge: the window's rounded corners show what lies
# behind it.
FRAME = 6


def digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def stamp(folder, version, names):
    """Write down that the pictures named were just taken, of this version."""
    data = {"app_version": str(version), "taken": datetime.date.today().isoformat(),
            "files": {name: digest(os.path.join(folder, name)) for name in names}}
    with open(os.path.join(folder, STAMP), "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, sort_keys=True)
        f.write("\n")


def load(folder):
    try:
        with open(os.path.join(folder, STAMP), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) and isinstance(data.get("files"), dict) else None


def problems(version, folder=STORE):
    """Why the pictures in folder may not go with this version; empty when they may."""
    data = load(folder)
    if data is None:
        return ["no record of the Store's pictures in %s: take them on %s" % (folder, version)]
    found = []
    if str(data.get("app_version")) != str(version):
        found.append("the pictures show %s, not %s" % (data.get("app_version"), version))
    if not data["files"]:
        found.append("the record names no picture")
    for name, sha in sorted(data["files"].items()):
        path = os.path.join(folder, name)
        if not os.path.isfile(path):
            found.append("%s is missing" % name)
        elif digest(path) != sha:
            found.append("%s changed after it was taken" % name)
    return found


def differs(a_path, b_path):
    """Whether two pictures differ inside the frame; a size apart counts."""
    from PIL import Image, ImageChops
    a = Image.open(a_path).convert("RGB")
    b = Image.open(b_path).convert("RGB")
    if a.size != b.size:
        return True
    inner = (FRAME, FRAME, a.width - FRAME, a.height - FRAME)
    return ImageChops.difference(a.crop(inner), b.crop(inner)).getbbox() is not None


def compare(new, old, pairs=None):
    """The set in new against the set in old: (changed, same, added). With
    pairs, each changed picture is drawn beside its old self there."""
    changed, same, added = [], [], []
    for name in sorted((load(new) or {}).get("files", {})):
        there = os.path.join(old, name)
        if not os.path.isfile(there):
            added.append(name)
        elif differs(os.path.join(new, name), there):
            changed.append(name)
        else:
            same.append(name)
    if pairs and changed:
        from PIL import Image
        os.makedirs(pairs, exist_ok=True)
        for name in changed:
            a = Image.open(os.path.join(old, name)).convert("RGB")
            b = Image.open(os.path.join(new, name)).convert("RGB")
            side = Image.new("RGB", (a.width + b.width + 20, max(a.height, b.height)), "red")
            side.paste(a, (0, 0))
            side.paste(b, (a.width + 20, 0))
            side.save(os.path.join(pairs, name))
    return changed, same, added


def install(shots, store=STORE, previous=PREVIOUS, pairs=CHANGED):
    """The retaken set into store, the set it replaces into previous;
    (changed, same, added) against it. Refused, said why, when the retaken
    set's own record does not hold."""
    data = load(shots)
    if data is None:
        sys.exit("%s has no %s: take the pictures with doc_screenshots.py's store scene" % (shots, STAMP))
    wrong = problems(data["app_version"], shots)
    if wrong:
        sys.exit("the retaken set does not hold: " + "; ".join(wrong))
    for folder in (previous, pairs):
        if os.path.isdir(folder):
            shutil.rmtree(folder)
    had = os.path.isdir(store) and any(n.endswith(".png") for n in os.listdir(store))
    result = compare(shots, store, pairs) if had else ([], [], sorted(data["files"]))
    if os.path.isdir(store):
        shutil.copytree(store, previous)
        shutil.rmtree(store)
    os.makedirs(store)
    for name in list(data["files"]) + [STAMP]:
        shutil.copy2(os.path.join(shots, name), os.path.join(store, name))
    return result


def main():
    if len(sys.argv) != 2:
        print("usage: py tools/msix/store_pictures.py <the folder the store scene wrote>")
        return 2
    changed, same, added = install(sys.argv[1])
    version = load(STORE)["app_version"]
    print("The Store's pictures of %s are in %s" % (version, STORE))
    if not changed and not added:
        print("   none changed from the set before: nothing to upload")
        return 0
    for name in changed + added:
        print("   upload %s%s" % (name, "" if name in changed else " (new)"))
    print("   unchanged: %s" % (", ".join(same) or "none"))
    if changed:
        print("   each changed one beside its old self, to be looked at (a date that only moved"
              " needs no upload): %s" % CHANGED)
    return 0


if __name__ == "__main__":
    sys.exit(main())
