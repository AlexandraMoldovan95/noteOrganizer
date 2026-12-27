"""Fail when something private would be published with the repository.

WHY THIS GATE EXISTS
--------------------
The repository is public: anyone can read its files, and the name and
address on every commit. Three things had crossed that line, each found
by hand: commits under an address that was not meant to be public (the
phone's repository, before 2026-10-28), a check here that spelled out
the home folder's name it guarded against (tools/audit_numbers.py, until
2026-12-27), and the site's build, which once listed its private words
as words. A rule that is only remembered is the kind that fails, so this
gate looks every time.

WHAT IT CHECKS
--------------
1. Every tracked text file, and the text inside the workbook, for the
   private words: an account, a home folder's name, two private
   folders. They are kept as SHA-256 digests by length, as the site's
   build keeps them (site/build.py, PRIVATE_WORDS), because listed as
   words the guard would publish what it guards.
2. No tracked file that must stay on this computer: a notebook or its
   settings, the file naming where the notebook lives, a crash log, a
   signing key or its passwords, the agent's live permission lists.
3. No secret written into a file: a signing password, a private key, a
   GitHub token.
4. Every commit's author and committer address, for the same words.

It names the file or commit and the kind of thing found, never the word.
Before it reads anything, it proves its matcher on a stand-in word, so a
pass cannot come from a matcher that finds nothing.

    py tools/check_private.py
"""

import hashlib
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The same digests as site/build.py's PRIVATE_WORDS: lowercased, by length.
PRIVATE_WORDS = {
    5: {"0d7d48a65e977aff4d6360550c5bd34225aa217a68b495a898708a3dd561e2a2"},
    6: {"ef034696c770ea75c312c7be5d421e4cb9872dfab54fd21ed388525d6e9d9389"},
    11: {"a8885707c07fe4e003bb49e0f1519239d48ca8454fd82e70d4d07ca1e997aa0e"},
    23: {"808a8aa57b09e9f4d849741fe212622e62e20c99f22cd7f3c1e534275cf2f769"},
}
# Commits made before this moment may carry a private address: none here.
GRANDFATHERED_BEFORE = None

NEVER_TRACKED = re.compile(
    r"(^|/)(notebook_location\.txt|notes_data[^/]*\.json|trash\.json|templates\.json"
    r"|crash_log\.txt|upload\.properties|local\.properties|settings\.local\.json)$"
    r"|^settings\.json$|^attachments/|(^|/)\.claude/settings\.json$"
    r"|\.(jks|keystore|p12|pfx|pem)$", re.IGNORECASE)
# (kind, pattern, the files it reads: an extension, or None for all). A
# line "storePassword = ..." is a password only in a .properties file: in
# the build script, the same words read one from the key's own file.
SECRETS = [
    ("a private key", re.compile(r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"), None),
    ("a GitHub token", re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{36}|github_pat_[A-Za-z0-9_]{40,})"), None),
    ("a signing password", re.compile(r"(?im)^\s*(?:storePassword|keyPassword)\s*=\s*\S"), ".properties"),
    ("a signing password", re.compile(r"(?:storePassword|keyPassword)\s*[=:(]\s*\"[^\"$]+\""), None),
]
BINARY = {".png", ".ico", ".gif", ".webp", ".jpg", ".jpeg", ".jar", ".zip", ".pdf", ".ttf", ".woff",
          ".woff2", ".exe", ".dll", ".msix"}


def private_tokens(tokens, words=PRIVATE_WORDS):
    """The tokens holding a private word, by its digest; never the word."""
    hits = set()
    for token in tokens:
        for length, digests in words.items():
            for at in range(len(token) - length + 1):
                if hashlib.sha256(token[at:at + length].encode("utf-8")).hexdigest() in digests:
                    hits.add(token)
    return hits


def tokens_of(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def prove_the_matcher():
    stand_in = "standinword"
    words = {len(stand_in): {hashlib.sha256(stand_in.encode()).hexdigest()}}
    if private_tokens(tokens_of("a xstandinwordx b"), words) != {"xstandinwordx"}:
        sys.exit("check_private: the matcher missed its stand-in word, so a pass would mean nothing")


def text_of(path):
    full = os.path.join(ROOT, path)
    ext = os.path.splitext(path)[1].lower()
    if ext in BINARY:
        return None
    if ext in (".xlsx", ".docx"):
        with zipfile.ZipFile(full) as z:
            return "\n".join(z.read(n).decode("utf-8", "replace")
                             for n in z.namelist() if n.endswith(".xml"))
    with open(full, "rb") as f:
        return f.read().decode("utf-8", "replace")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True,
                          timeout=120).stdout


def main():
    import guest  # the memory ceiling, before git starts (tools/guest.py)
    guest.settle(heavy=False)
    prove_the_matcher()
    problems = []
    files = [p for p in git("ls-files", "-z").decode("utf-8").split("\0") if p]
    texts = {}
    for path in files:
        if NEVER_TRACKED.search(path):
            problems.append("%s: a file that must stay on this computer is tracked" % path)
        if not os.path.isfile(os.path.join(ROOT, path)):
            continue
        text = text_of(path)
        if text is None:
            continue
        texts[path] = text
        for kind, pattern, only in SECRETS:
            if (only is None or path.lower().endswith(only)) and pattern.search(text):
                problems.append("%s: holds %s" % (path, kind))
    by_token = {}
    for path, text in texts.items():
        for token in tokens_of(text):
            by_token.setdefault(token, []).append(path)
    for token in private_tokens(by_token):
        for path in by_token[token]:
            problems.append("%s: holds a private word" % path)

    log = git("log", "--format=%H%x00%ae%x00%ce%x00%ct%x01").decode("utf-8", "replace")
    commits = [c.strip().split("\0") for c in log.split("\x01") if c.strip()]
    for sha, author, committer, when in commits:
        if GRANDFATHERED_BEFORE is not None and int(when) < GRANDFATHERED_BEFORE:
            continue
        if private_tokens(tokens_of(author + " " + committer)):
            problems.append("commit %s: its author or committer address holds a private word" % sha[:9])

    if problems:
        print("Something private would be published:")
        for p in sorted(set(problems)):
            print("  " + p)
        sys.exit(1)
    print("Nothing private: %d tracked file(s) read, %d commit(s)' addresses, no file that must "
          "stay here, no secret." % (len(texts), len(commits)))


if __name__ == "__main__":
    main()
