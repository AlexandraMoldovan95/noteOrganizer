"""Fail when something private would be published with the repository.

WHY THIS GATE EXISTS
--------------------
The repository is public: anyone can read its files, its history, and
the name, address and message of every commit. Three things had crossed
that line, each found by hand: commits under an address that was not
meant to be public (the phone's repository, before 2026-10-28), a check
here that spelled out the home folder's name it guarded against
(tools/audit_numbers.py, until 2026-12-27), and the site's build, which
once listed its private words as words. A rule that is only remembered
is the kind that fails, so this gate looks every time.

WHAT IT CHECKS
--------------
1. Every tracked file's name and text, the workbook's text included,
   for the private words: an account, a home folder's name, two private
   folders. They are kept as SHA-256 digests by length, as the site's
   build keeps them (site/build.py, PRIVATE_WORDS), so the gate does not
   spell out what it guards. A file it cannot read as text (NUL bytes
   and no byte-order mark) fails rather than passing unread.
2. No tracked file that must stay on this computer: a notebook or its
   settings, the file naming where the notebook lives, a crash log, a
   signing key or its passwords, the agent's live permission lists.
3. No secret written into a file: a signing password, a private key, a
   GitHub token.
4. Every commit's names, addresses and message, for the same words.
5. Every file the commits not yet on origin/main change, as each commit
   left it, read from git's objects and put through the same checks as
   the tree (its name, a file that must stay here, a secret, a private
   word): a word added in one commit and taken out in the next is
   published all the same once pushed.

It names the file or commit and the kind of thing found, never the word,
and never a file name that holds one when it runs in CI, whose logs are
public. It refuses a cut history (a shallow clone), whose commits it
could not all read, and before it reads anything it proves its matcher
on a stand-in word, so a pass cannot come from a matcher that finds
nothing.

    py tools/check_private.py
"""

import hashlib
import io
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
# Commits made before this moment are not read: none here.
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
# Longest first: the UTF-32 mark begins with the UTF-16 one.
BOMS = [(b"\xff\xfe\x00\x00", "utf-32-le"), (b"\x00\x00\xfe\xff", "utf-32-be"),
        (b"\xff\xfe", "utf-16-le"), (b"\xfe\xff", "utf-16-be"), (b"\xef\xbb\xbf", "utf-8")]
UNREADABLE = object()
IN_CI = bool(os.environ.get("CI"))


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


def holds_private(text):
    return bool(private_tokens(tokens_of(text)))


def prove_the_matcher():
    stand_in = "standinword"
    words = {len(stand_in): {hashlib.sha256(stand_in.encode()).hexdigest()}}
    if private_tokens(tokens_of("a xstandinwordx b"), words) != {"xstandinwordx"}:
        sys.exit("check_private: the matcher missed its stand-in word, so a pass would mean nothing")


def decode(data):
    for bom, encoding in BOMS:
        if data.startswith(bom):
            return data[len(bom):].decode(encoding, "replace")
    if b"\0" in data:
        return UNREADABLE
    return data.decode("utf-8", "replace")


def text_from(path, data):
    """A file's text, None for a picture or the like, UNREADABLE if neither."""
    ext = os.path.splitext(path)[1].lower()
    if ext in BINARY:
        return None
    if ext in (".xlsx", ".docx"):
        try:
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                return "\n".join(z.read(n).decode("utf-8", "replace")
                                 for n in z.namelist() if n.endswith(".xml"))
        except zipfile.BadZipFile:
            return UNREADABLE
    return decode(data)


def git(*args, data=None):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=True,
                          input=data, timeout=120).stdout


def shown(path):
    """A file's name for the report: not in CI's public log if it holds a word."""
    return "a tracked file (its name holds the word; run this here to see it)" \
        if IN_CI and holds_private(path) else path


def check_file(path, data, problems, where=""):
    """One file's name, and its text unless data is None: the same for the
    tree and for each commit not yet published. Returns the text it read."""
    name = where + shown(path)
    if holds_private(path):
        problems.append("%s: its name holds a private word" % name)
    if NEVER_TRACKED.search(path):
        problems.append("%s: a file that must stay on this computer is tracked" % name)
    if data is None:
        return None
    text = text_from(path, data)
    if text is UNREADABLE:
        problems.append("%s: not text the gate can read (NUL bytes, no byte-order mark); "
                        "if it is not text, its kind belongs in BINARY" % name)
        return None
    if text is None:
        return None
    for kind, pattern, only in SECRETS:
        if (only is None or path.lower().endswith(only)) and pattern.search(text):
            problems.append("%s: holds %s" % (name, kind))
    return text


def check_tree(problems):
    files = [p for p in git("ls-files", "-z").decode("utf-8").split("\0") if p]
    texts = {}
    for path in files:
        full = os.path.join(ROOT, path)
        data = None
        if os.path.isfile(full):
            with open(full, "rb") as f:
                data = f.read()
        text = check_file(path, data, problems)
        if text is not None:
            texts[path] = text
    by_token = {}
    for path, text in texts.items():
        for token in tokens_of(text):
            by_token.setdefault(token, []).append(path)
    for token in private_tokens(by_token):
        for path in by_token[token]:
            problems.append("%s: holds a private word" % shown(path))
    return len(texts)


def check_commits(problems):
    log = git("log", "--format=%H%x00%ae%x00%ce%x00%an%x00%cn%x00%ct%x00%B%x01").decode("utf-8", "replace")
    commits = [c.strip().split("\0", 6) for c in log.split("\x01") if c.strip()]
    for sha, ae, ce, an, cn, when, message in commits:
        if GRANDFATHERED_BEFORE is not None and int(when) < GRANDFATHERED_BEFORE:
            continue
        if holds_private(ae + " " + ce):
            problems.append("commit %s: its author's or committer's address holds a private word" % sha[:9])
        if holds_private(an + " " + cn):
            problems.append("commit %s: its author's or committer's name holds a private word" % sha[:9])
        if holds_private(message):
            problems.append("commit %s: its message holds a private word" % sha[:9])
    return len(commits)


def blobs(shas):
    """Each blob's bytes, read from git's objects, never from a patch."""
    out = git("cat-file", "--batch", data="\n".join(shas).encode() + b"\n")
    found, at = {}, 0
    while at < len(out):
        end = out.index(b"\n", at)
        head = out[at:end].split()
        if len(head) < 3:       # "<sha> missing"
            at = end + 1
            continue
        size = int(head[2])
        found[head[0].decode()] = out[end + 1:end + 1 + size]
        at = end + 1 + size + 1
    return found


def check_unpublished(problems):
    """Every file the commits not yet on origin/main change, as each left it,
    through check_file; None with no origin/main to measure from."""
    try:
        git("rev-parse", "--verify", "-q", "origin/main")
    except subprocess.CalledProcessError:
        return None
    revs = git("rev-list", "origin/main..HEAD").decode().split()
    for sha in revs:
        # -z: names come as they are, NUL-ended, with no quoting or patch to misread.
        fields = git("diff-tree", "-r", "-m", "--root", "--no-renames", "--no-commit-id", "-z",
                     "--diff-filter=AMT", sha).split(b"\0")
        changed = []
        for meta, path in zip(fields[0::2], fields[1::2]):
            parts = meta.decode().split()
            if len(parts) >= 4 and parts[1] not in ("160000", "000000"):
                changed.append((parts[3], path.decode("utf-8", "replace")))
        contents = blobs(sorted({blob for blob, _ in changed}))
        for blob, path in changed:
            text = check_file(path, contents.get(blob, b""), problems, "commit %s: " % sha[:9])
            if text is not None and holds_private(text):
                problems.append("commit %s: %s: holds a private word" % (sha[:9], shown(path)))
    return len(revs)


def main():
    import guest  # the memory ceiling, before git starts (tools/guest.py)
    guest.settle(heavy=False)
    prove_the_matcher()
    if git("rev-parse", "--is-shallow-repository").strip() == b"true":
        sys.exit("check_private: the history is cut (a shallow clone), so not every commit can be "
                 "read; fetch it whole (fetch-depth: 0)")
    problems = []
    files = check_tree(problems)
    commits = check_commits(problems)
    unpublished = check_unpublished(problems)
    if problems:
        print("Something private would be published:")
        for p in sorted(set(problems)):
            print("  " + p)
        sys.exit(1)
    lines = ("no origin/main, so no commit's files" if unpublished is None
             else "the files of %d commit(s) not yet on origin/main" % unpublished)
    print("Nothing private: %d tracked file(s) and their names, %d commit(s)' names, addresses and "
          "messages, %s; no file that must stay here, no secret." % (files, commits, lines))


if __name__ == "__main__":
    main()
