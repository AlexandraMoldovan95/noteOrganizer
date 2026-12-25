"""build_msix.py packs nothing for the Store with the Store's pictures of another version.

tools/msix/store_pictures.py says why the gate exists (the phone's 1.3.2
reached review with 0.15.2's pictures). This proves, on sets made here in a
temporary folder, that:

* a set of this version passes; one of another version, a picture changed or
  missing after it was taken, and no record at all, are each refused;
* the comparison names a changed picture, an unchanged one and a new one,
  and does not count the few pixels at the frame, where the window's rounded
  corners show what lies behind it -- every picture of 2026-12-25 differed
  there and nowhere else;
* putting a retaken set in place keeps the one it replaces and draws each
  changed picture beside its old self;

and that the two tools are wired to it, read in their source: the store
scene writes the record, and build_msix.py asks for it before it packs. A
gate nobody calls refuses nothing.

Run: py tools/check_store_pictures.py
"""
import ast
import os
import sys
import tempfile

from PIL import Image

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "msix"))
import store_pictures as sp  # noqa: E402

NAMES = ["store-1-main.png", "store-2-light.png"]
failures = []


def check(what, ok):
    if not ok:
        failures.append(what)


def picture(folder, name, colour, dot=None, size=(64, 48)):
    image = Image.new("RGB", size, colour)
    if dot:
        image.putpixel(dot, (255, 0, 0))
    image.save(os.path.join(folder, name))


def a_set(folder, version, colour=(30, 30, 60)):
    os.makedirs(folder, exist_ok=True)
    for name in NAMES:
        picture(folder, name, colour)
    sp.stamp(folder, version, NAMES)


def gate_cases():
    with tempfile.TemporaryDirectory() as folder:
        check("no record at all is refused", any("no record" in p for p in sp.problems("1.2.0", folder)))
        a_set(folder, "1.2.0")
        check("a set of this version passes", sp.problems("1.2.0", folder) == [])
        check("a set of another version is refused",
              any("show 1.2.0, not 1.3.0" in p for p in sp.problems("1.3.0", folder)))
        picture(folder, NAMES[1], (0, 0, 0))
        check("a picture changed after it was taken is refused",
              any("store-2-light.png changed" in p for p in sp.problems("1.2.0", folder)))
        os.remove(os.path.join(folder, NAMES[1]))
        check("a missing picture is refused",
              any("store-2-light.png is missing" in p for p in sp.problems("1.2.0", folder)))


def compare_cases():
    with tempfile.TemporaryDirectory() as root:
        old, new = os.path.join(root, "old"), os.path.join(root, "new")
        a_set(old, "1.1.0")
        os.makedirs(new)
        picture(new, NAMES[0], (30, 30, 60), dot=(1, 46))         # a corner, behind the window
        picture(new, NAMES[1], (30, 30, 60), dot=(32, 24))        # the window itself
        picture(new, "store-3-calendar.png", (30, 30, 60))
        sp.stamp(new, "1.2.0", NAMES + ["store-3-calendar.png"])
        changed, same, added = sp.compare(new, old)
        check("a pixel at the frame is not a change", same == [NAMES[0]])
        check("a pixel inside the window is a change", changed == [NAMES[1]])
        check("a picture the set did not have is new", added == ["store-3-calendar.png"])
        picture(new, NAMES[0], (30, 30, 60), size=(64, 50))
        check("a picture of another size is a change", sp.differs(os.path.join(new, NAMES[0]),
                                                                  os.path.join(old, NAMES[0])))


def install_cases():
    with tempfile.TemporaryDirectory() as root:
        store, previous, pairs = (os.path.join(root, n) for n in ("store", "previous", "pairs"))
        first, second = os.path.join(root, "first"), os.path.join(root, "second")
        a_set(first, "1.2.0")
        changed, same, added = sp.install(first, store, previous, pairs)
        check("a first set is all new", added == sorted(NAMES) and not changed)
        check("the set put in place passes for its version", sp.problems("1.2.0", store) == [])
        os.makedirs(second)
        picture(second, NAMES[0], (30, 30, 60))
        picture(second, NAMES[1], (30, 30, 60), dot=(32, 24))
        sp.stamp(second, "1.3.0", NAMES)
        changed, same, added = sp.install(second, store, previous, pairs)
        check("the changed picture is named", changed == [NAMES[1]] and same == [NAMES[0]])
        check("the set it replaced is kept", sp.problems("1.2.0", previous) == [])
        check("the changed picture is drawn beside its old self",
              os.path.isfile(os.path.join(pairs, NAMES[1])))
        check("the store now holds the new version's set", sp.problems("1.3.0", store) == [])


def calls(path, function):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef) and node.name == function:
            out = []
            for sub in ast.walk(node):
                if isinstance(sub, ast.Call):
                    f = sub.func
                    name = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                    out.append((sub.lineno, name, ast.unparse(sub)))
            return sorted(out)
    return []


def wiring_cases():
    build = calls(os.path.join(HERE, "msix", "build_msix.py"), "main")
    asked = [line for line, name, _t in build if name == "problems"]
    packed = [line for line, name, _t in build if name == "pack"]
    check("build_msix.py asks for the pictures before it packs",
          asked and packed and asked[0] < packed[0])
    scene = calls(os.path.join(HERE, "doc_screenshots.py"), "store_set")
    check("the store scene writes down what it took",
          any(name == "stamp" and "APP_VERSION" in text for _l, name, text in scene))


gate_cases()
compare_cases()
install_cases()
wiring_cases()
if failures:
    print("The Store's pictures are not held as they should be:")
    for line in failures:
        print("  - " + line)
    sys.exit(1)
print("build_msix.py packs nothing for the Store with pictures of another version: every refusal, "
      "the comparison and the putting in place hold, and the two tools are wired to the record.")
