"""Fail when the app's code could reach the network, or open something
outside the app from a place nobody has looked at.

WHY THIS GATE EXISTS
--------------------
The privacy policy says the Windows app connects to nothing, and the
Microsoft Store's listing says it keeps everything on the computer. Until
2026-12-27 nothing held that but reading the code: one import of urllib,
added for a good reason one day, would have made the policy untrue with
every check still green. This gate is the policy's sentence, held.

WHAT IT CHECKS
--------------
In the entry file and every module of noteorganizer/, read as Python
(never run):

1. No network module is imported: urllib, socket, http, ssl, requests and
   the rest of NETWORK, nor any of them by importlib or __import__ with a
   name in a string. An import by a name not written in the code fails
   too, since what it imports cannot be read.
2. Nothing starts another program (subprocess): curl would reach the
   network as surely as urllib.
3. The doors to the outside stay where they are, each one looked at:
   webbrowser only in _open_in_browser, which opens only the privacy
   policy and the Store's review page; os.startfile only in the functions
   of STARTFILE_AT, which open a note's file, a folder, an attachment or
   the licenses. A new door is a deliberate change to this file.

    py tools/check_no_network.py
"""

import ast
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NETWORK = {"urllib", "urllib2", "urllib3", "socket", "socketserver", "http", "ssl", "requests",
           "httpx", "aiohttp", "ftplib", "smtplib", "poplib", "imaplib", "nntplib", "telnetlib",
           "xmlrpc", "websocket", "websockets", "asyncio", "wsgiref", "subprocess"}
SETTINGS = "noteorganizer/ui/settings_page.py"
# Where webbrowser may be used, and the only pages it is given.
BROWSER_AT = {(SETTINGS, "_open_in_browser")}
BROWSER_PAGES = {"diagnostics.PRIVACY_URL", "diagnostics.STORE_REVIEW_URL"}
# The functions that open a file or a folder of the person's with os.startfile.
STARTFILE_AT = {
    ("note_organizer.py", "export_note_as_file"),
    ("note_organizer.py", "_bulk_export_run"),
    ("noteorganizer/ui/attachments.py", "_open_externally"),
    (SETTINGS, "open_folder"),
    (SETTINGS, "_open_licenses"),
}


def app_files():
    found = ["note_organizer.py"]
    for folder, _, names in os.walk(os.path.join(ROOT, "noteorganizer")):
        for name in names:
            if name.endswith(".py"):
                rel = os.path.relpath(os.path.join(folder, name), ROOT)
                found.append(rel.replace(os.sep, "/"))
    return sorted(found)


def top(module):
    return (module or "").split(".")[0]


def check(path, tree, problems):
    def visit(node, func):
        for child in ast.iter_child_nodes(node):
            inner = child.name if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)) else func
            where = "%s:%d" % (path, getattr(child, "lineno", 0))
            if isinstance(child, ast.Import):
                for alias in child.names:
                    if top(alias.name) in NETWORK:
                        problems.append("%s imports %s" % (where, alias.name))
                    if top(alias.name) == "webbrowser" and path != SETTINGS:
                        problems.append("%s imports webbrowser, a door to the outside" % where)
            elif isinstance(child, ast.ImportFrom):
                if top(child.module) in NETWORK:
                    problems.append("%s imports from %s" % (where, child.module))
                if top(child.module) == "webbrowser":
                    problems.append("%s imports from webbrowser: use the module where it is" % where)
            elif isinstance(child, ast.Call):
                name = ast.unparse(child.func)
                if name in ("importlib.import_module", "import_module", "__import__"):
                    arg = child.args[0] if child.args else None
                    if not (isinstance(arg, ast.Constant) and isinstance(arg.value, str)):
                        problems.append("%s imports by a name not written here" % where)
                    elif top(arg.value) in NETWORK:
                        problems.append("%s imports %s by its name" % (where, arg.value))
                if name.startswith("webbrowser.") and (path, inner) not in BROWSER_AT:
                    problems.append("%s opens the browser outside _open_in_browser" % where)
                if name.endswith("_open_in_browser"):
                    pages = [ast.unparse(a) for a in child.args]
                    if len(pages) != 1 or pages[0] not in BROWSER_PAGES:
                        problems.append("%s opens a page that is not the policy or the review page: %s"
                                        % (where, ", ".join(pages) or "none"))
                if name in ("os.startfile", "startfile") and (path, inner) not in STARTFILE_AT:
                    problems.append("%s opens something with os.startfile from a new place (%s)"
                                    % (where, inner or "module level"))
            visit(child, inner)
    visit(tree, None)


def main():
    problems = []
    files = app_files()
    for path in files:
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            check(path, ast.parse(f.read(), path), problems)
    if problems:
        print("The app could reach the network, or open something from a new place:")
        for p in problems:
            print("  " + p)
        sys.exit(1)
    print("No network: %d file(s) of the app read; no network module, no other program, the "
          "browser only for the policy and the review page, os.startfile in its %d places."
          % (len(files), len(STARTFILE_AT)))


if __name__ == "__main__":
    main()
