"""What the build ships is what is tested, and its licenses say so.

The .exe carries the Pillow installed where it is built, and the licenses
in THIRD_PARTY_NOTICES.txt. NoteOrganizer.spec stops a build whose Pillow
is not the one requirements.txt pins, or whose licenses are stale. This
holds the rest of the chain on every run of the gates: the Linux image
installs that same Pillow, the licenses name it, and the build still
bundles the file About opens. CI once tested a newer Pillow than the .exe
shipped, because nothing pinned it.

    py tools/check_shipped.py
"""
import io
import os
import re
import sys

import guest  # noqa: E402 -- the memory ceiling, before the app's code (tools/guest.py)

guest.settle(heavy=False)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from noteorganizer.core import diagnostics  # noqa: E402 -- after the path


def text(*parts):
    path = os.path.join(ROOT, *parts)
    if not os.path.isfile(path):
        return ""
    with io.open(path, encoding="utf-8") as fh:
        return fh.read()


def uses_imagemath():
    """The app's own files that name Pillow's ImageMath. Dependabot's alert
    #1 (ImageMath's division and modulo, no fix yet) was dismissed on
    2026-12-25 as code the app never uses, on the owner's condition that it
    is reopened the day the app does."""
    shipped = [os.path.join(ROOT, "note_organizer.py")]
    for folder, _dirs, files in os.walk(os.path.join(ROOT, "noteorganizer")):
        shipped += [os.path.join(folder, f) for f in files if f.endswith(".py")]
    return sorted(os.path.relpath(p, ROOT) for p in shipped
                  if "ImageMath" in text(os.path.relpath(p, ROOT)))


def main():
    pin = re.search(r"^Pillow==(\S+)$", text("requirements.txt"), re.M)
    pillow = pin.group(1) if pin else None
    # Not shipped: the test plan's gate reads the workbook with it, in CI
    # (docs.yml) and in the image, which runs every gate.
    pin = re.search(r"pip install openpyxl==(\S+)$", text(".github", "workflows", "docs.yml"), re.M)
    openpyxl = pin.group(1) if pin else None
    imagemath = uses_imagemath()
    checks = [
        ("requirements.txt pins Pillow to one version", pillow is not None),
        ("the Linux image installs the pinned Pillow (%s)" % pillow,
         bool(pillow) and ("Pillow==%s\n" % pillow) in text("tools", "linux-ci", "Dockerfile")),
        ("the Linux image installs the openpyxl docs.yml installs (%s)" % openpyxl,
         bool(openpyxl) and ("openpyxl==%s\n" % openpyxl) in text("tools", "linux-ci", "Dockerfile")),
        ("%s holds the licenses of that Pillow" % diagnostics.NOTICES,
         bool(pillow) and ("\nPillow %s (" % pillow) in text(diagnostics.NOTICES)),
        ("NoteOrganizer.spec bundles %s where About looks for it" % diagnostics.NOTICES,
         re.search(r"\(\s*'%s'\s*,\s*'\.'\s*\)" % re.escape(diagnostics.NOTICES),
                   text("NoteOrganizer.spec")) is not None),
        # 754 of 975 files, unpacked and scanned one by one at every install.
        ("NoteOrganizer.spec leaves out Tcl's time zones and Tcl's and Tk's translations",
         re.search(r"UNUSED_TCL = \('_tcl_data/tzdata/', '_tcl_data/msgs/', '_tk_data/msgs/'\)",
                   text("NoteOrganizer.spec")) is not None
         and "\na.datas = _leave_out_unused_tcl(a.datas)\n" in text("NoteOrganizer.spec")),
        ("the app uses no ImageMath, so Dependabot's alert #1 stays dismissed",
         not imagemath),
    ]
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print("  %s  %s" % ("ok  " if ok else "FAIL", name))
    if imagemath:
        print("ImageMath is in %s: reopen Dependabot's alert #1 (Security, Dependabot, Closed), "
              "and update Pillow once a release fixes it." % ", ".join(imagemath))
    if failed:
        print("%d of %d failed: the steps are in docs/RELEASE_WINDOWS.md, "
              "\"Updating Pillow\"." % (len(failed), len(checks)))
        return 1
    print("What the build ships is what is tested (%d checks)." % len(checks))
    return 0


if __name__ == "__main__":
    sys.exit(main())
