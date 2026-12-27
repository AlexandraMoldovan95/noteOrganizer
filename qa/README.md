# The qa suite — read me before touching a guarded surface

Nine scripts, about 3,700 checks (the eight unit suites beside them bring the
whole run to about 5,000; `tools/run_tests.py` counts them), all driving the real app headlessly (Xvfb on
Linux CI, real Windows Tk on the Windows CI job and every dev machine).
The manual half of the QA story sits beside them:
`NoteOrganizer_TestPlan.xlsx`, the structured test plan for scenarios
easier to eyeball than to automate.

What all of it actually executes is measured: `py tools/run_coverage.py`
prints the line-coverage total, the per-file table and the largest
never-executed regions — 90.8% of the app's lines when last measured on
Windows, on 8 November 2026 (89.2% on 3 October). CI measures on Linux, which runs fewer Windows-only branches,
and fails a run below 80%. A line executed is not a line checked: whether
a check bites is what the mutants answer.

The ledger where agents' "NOT COVERED" confessions received their
verdicts until October 2026 is
[archived](../docs/archive/COVERAGE_LEDGER.md) with its last ones; the
floor in CI is the guard that runs every time.

## How we test, in one page

Every pull request that changes more than the documentation runs the
static gates, the unit suites and the qa suite on Windows and on Linux,
and measures coverage on Linux (`tests.yml`). A change to Markdown or the
test plan cannot break the app, so it runs only the three gates that read
them, on Linux (`docs.yml`). `py tools/run_tests.py` runs all of it on a
developer's machine, from a scratch copy outside the project. The rest
runs on demand, as the table says. Every workflow's token may only read
the code (`permissions: contents: read`): nothing in CI pushes, comments
or publishes. Every action is pinned to the commit its tag named when it
was chosen, the tag beside it; `tools/check_workflows.py` holds both, and
says how to move an action to a newer release.

| Layer | What it is | When it runs | What it catches |
|---|---|---|---|
| Static gates | Seventeen `tools/check_*.py` scripts, seconds in all | Fourteen on every pull request that changes code; the test plan's, the links' and the English one on every one that changes a document or the plan; the private one on every push and pull request, whatever it changes | A tool that starts the app or a suite before taking the machine's turn and its memory ceiling; a name used but never defined, or defined twice; a method lost from the app class; a judgement about a note written out twice; a dead documentation link; a count of the test plan written down wrong; Romanian in anything public; a script that wipes its folder with no deny rule; a long story told in a comment; text below WCAG contrast; a mutant that no longer finds the code it mutates; a Pillow CI tests that the `.exe` does not ship; a workflow whose token may write, or an action not pinned to a commit; a change to the app's code that names no mutant, nor why it has none; a package for the Store with its pictures of another version; a private word, a secret or a file that must stay on this computer in what the repository publishes, or a private address on a commit; a network module, another program started, or a new place that opens the browser or a file, in the app's code |
| Unit suites | Eight `test_*.py`, no window for seven of them | Every pull request | Dates, repeats, the calculator, tables, rich text, data safety, a note's identity, spelling |
| The qa suite | Nine scripts, about 3,700 checks, driving the real app headlessly | Every pull request | What a person would notice: a note that must survive a restart, a share code or a backup; formatting and tables that must come back exactly; a question that must not lose what was typed |
| Stories | Three scripts that press the buttons a person presses, restart the app and photograph it | On demand: by hand, or from the Actions tab | A screen that changed shape; a route nobody asked a check about |
| Mutants | `tools/mutate.py` and its catalogue: the ones worth re-running, and 2 that test the runner | On demand, the same way. Most mutants were one-off runs while a fix was made, named in its commit | A check that stays green with its fix taken away |
| Coverage | `tools/run_coverage.py` | Every pull request, with a floor of 80% | Code no test reaches |
| The test plan | `NoteOrganizer_TestPlan.xlsx`, 1,033 cases on 25 December 2026 ([an excerpt](../docs/TEST_PLAN_EXCERPT.md)) | By a person, on the built `.exe` | What needs a person: how a screen reads, the built `.exe`, real hardware — each row says whether a script already walks it |

A fix lands with a check that fails when the fix is taken away, and a
flaky check is treated as a bug in the check, never re-run until green
(see [the house rules](#house-rules-for-new-checks)). The flakes this
suite has had, and what each one really was:

| What was seen | What it really was | What ended it |
|---|---|---|
| qa1 crashed about one run in twenty-six; a green check failed one morning | The app's first-run migration adopted the developer's real notebook into every run | A hermetic seed above the import in every script, refusing a real notebook ([story](../docs/ISSUES_LOG.md#the-tests-that-borrowed-the-notebook)) |
| A qa2 popup check failing three runs of three on one machine, passing on another | Tk drops a generated click, in silence, aimed at a widget with no native window yet — and a test never owns the desktop's foreground, so its popups were hidden | Every generated click asks for the widget's window first, through one helper; popup visibility pinned ([story](../docs/ISSUES_LOG.md#the-click-that-was-never-delivered)) |
| A qa1 undo check red on Linux only, green on a re-run | A relay of autosave timers nothing tracked; one save landed between two presses of a held key | The app cancels a waiting timer instead of forgetting it; checks ask Tcl which timers wait ([story](../docs/ISSUES_LOG.md#the-save-that-forgot-the-next-one)) |
| A qa1 paste check red on a developer machine, three times | Windows' clipboard history held the shared clipboard for an instant | A stand-in clipboard inside the process, for every app the suite builds ([story](../docs/ISSUES_LOG.md#the-clipboard-the-tests-shared-with-whoever-was-at-the-machine)) |
| A suite stood still for its whole ten-minute timeout | A question a check left on screen, with nothing to answer it | The shared support answers a question still waiting after 20 seconds with its safe button, and fails the run ([0.84.338](../CHANGELOG.md#084338--2026-10-03)) |
| A layout photographed half laid out | A mouse button held in another program: the window waits for a drag to end before laying out | The suite answers "no button held" for every app it builds ([story](../docs/ISSUES_LOG.md#the-month-that-was-two-hundred-windows)) |
| Focus checks failing when two suites ran together | Two app windows on one desktop, taking the keyboard from each other | One GUI suite at a time; `run_tests.py` runs them in turn |

## What each script owns

| Script | Primary ground |
|---|---|
| `qa1` | notes, categories, templates — plus the editor's heaviest surfaces: tables, rich text, the find bar, bulk actions |
| `qa2` | recurrence, calendar, duplicates — and every long list built past what one frame can scroll through, asked for its last row |
| `qa3` | trash, sharing, import/export |
| `qa4` | theming, stress tests, leak regression — and the note list drawn a screenful at a time, with a save redrawing one card |
| `qa5` | corrupt data, edge cases |
| `qa6` | grouping, settings, attachments, multi-feature combinations — and every control in sight, on every page, at an ordinary and the smallest window, and on a screen scaled to 150% and 200% (Sharp text); every control a click acts on within Tab's reach, and what Tab lands on in sight; spelling, with a stand-in dictionary |
| `qa7` | calendar delete, the month drawn on one canvas, the calendar History register, multi-select, image preview, opening an attachment (what opens unasked, what asks and how, the name shown), autosave & memory fixes |
| `qa8` | search debounce, background-timer robustness |
| `qa9` | the template editor (its tables, live preview, name conflicts, click-away), questions and popups by keyboard (Escape and Enter), Settings sections, Statistics, Duplicates, the image preview, the short window — begun as the nested-dropdown-inside-popup fix |

Beside the GUI suite run eight standalone **unit suites**, each runnable on
its own (`py test_<name>.py`, from a scratch copy like everything else):
`test_recurrence`, `test_calculator`, `test_data_safety`, `test_richtext`,
`test_tables`, `test_note_identity` and `test_spelling` need no GUI;
`test_entry_module_identity` builds a window — it guards against a second
copy of the entry module.

Each script's section comments (`# ----` headings) carry the finer print.
"Primary" matters: checks
about one surface deliberately live in several files — which is the
first of two things here that are not obvious from the file names, and
both have cost a red CI run to learn:

## The seam map: one surface, many guards

A check about one UI surface does not necessarily live in "its" file.
The bulk-action bar taught this the expensive way: it was resized in a
round that updated qa1's checks — and a reconstruction-based check in
**qa7** (written months earlier) went red only on CI. **When you change
one of the surfaces below, sweep every file listed for it**, not just
the one you happen to be editing:

| Surface | Guarded in |
|---|---|
| Bulk-action bar / selection mode | **qa1**, qa7, qa3, qa4, qa9, qa5, qa6 |
| Theming (apply/track/toggle) | **qa1**, **qa4**, qa5, qa6 |
| Autosave (debounce, guards, flush) | **qa5**, **qa1**, qa6, qa7, qa8, qa3, qa4, qa2, qa9 |
| Editor page scroll/canvas | **qa1**, **qa6**, qa8 |
| Note list (refresh, scroll guards, grouping) | **qa4**, qa1, qa6, qa7, qa9, qa3, qa8, qa2, qa5 |
| Tables / drawn grids | **qa1**, qa5, qa7, qa6, qa8, qa3 |
| Find in note (Ctrl+F) / find bar | **qa1**, qa8, qa5 |
| Templates | **qa9**, **qa6**, qa1, qa3, qa2, qa7, qa4 |
| Settings panels | **qa6**, qa3, qa9, qa4, qa7, qa2, qa1, qa5, qa8 |
| Calendar | **qa7**, qa5, qa6, qa2, qa4, qa1, qa9, qa8, qa3 |
| Trash | **qa3**, **qa6**, qa7, qa2, qa5, qa9, qa1, qa4 |
| Share codes | **qa3**, qa5, qa1, qa4, qa9, qa6 |
| Export (files, backup) | **qa3**, qa1, qa6, qa8, qa9, qa4, qa5, qa7 |
| Attachments | **qa7**, qa6, qa3, qa1, qa5, qa4, qa8, qa2 |
| Recurrence / occurrences | **qa5**, qa7, qa2, qa3, qa6, qa1, qa8, qa4, qa9 |
| Checklist | **qa1**, qa2, qa6, qa3, qa7, qa5, qa4, qa9, qa8 |
| Formatting / rich text | **qa1**, qa3, qa5, qa6, qa2, qa9, qa8, qa7 |

Bold = the heavy owner(s): a file carrying at least a quarter of a
surface's mentions (and three at least), or leading the next one by more
than double.

**Regenerate it rather than editing it** — `py tools/regen_seam_map.py`
prints the table above, plus the raw per-file counts it came from. The
table used to be refreshed by hand and drifted through three audit
rounds without anyone re-running it (coverage-ledger C8): three whole
surfaces were missing — recurrence/occurrences, the checklist and rich
text — and several rows named fewer files than actually guard them, so
a sweep that trusted it would have skipped exactly the file that went
red on CI last time. Counts are mentions, not checks; they say where a
surface is *touched*, which is what a sweep needs.

## Running anything here

**Never in place.** Every script wipes `*.json` and `attachments/` in
its working directory first — run from the project root, that is the
real notebook (it has happened; see [CLAUDE.md](../CLAUDE.md),
"QA testing safety").
`py tools/run_tests.py` does the whole safe-scratch ritual for you and
is the verdict that counts before a push; `py tools/pre_push_check.py`
is the static half (the cheap gates CI runs first, compile-all
included; its docstring lists them) you run before *every* push. The CI's **Linux leg** runs locally too, in
Docker, through one door: `py tools/linux_ci.py` (the image is built
once with `py tools/linux_ci.py --build`; `py tools/linux_ci.py qa5` runs
one script, `--script qa/probe_bar_width.py` a probe, and `--probe
<file>` an audit's own probe from a folder below the temporary folder,
which it sees as `/work`), so the Xvfb-only
behaviours that used to surface as red CI runs can be caught before the
push. Never a bare docker command of your own: a docker client that is
killed leaves its container running in Docker's VM, out of sight, beside
the next run. The runner names the container, gives it 1,536 MB with no
swap, two CPUs, a time limit inside it and docker's init, removes it on
every way out, and ends by printing its memory peak. The container sees
a copy of what git tracks, as the working tree has it — never a file
git does not track, whether or not the ignore list names it (a
notebook, its backups, settings, a Trash kept aside as unreadable), nor
what a link or a junction at a tracked name points at: such a name
refuses the run. A new file is shown once git knows it (`git add -N`). It has no network,
and nothing in it is writable but a `/tmp` of 512 MB held inside its
memory, so Docker's virtual disk, which never gives space back, does not
grow.

### A test run is a guest on the computer it runs on

Every runner calls `guest.settle()` (`tools/guest.py`) before it builds
the app or starts anything. The gate "a test run is a guest"
(`tools/check_guest.py`) finds runners by what they do — an import of
the app, the app built, a process started — reads each one's paths with
the syntax tree, and fails one that starts anything first. Three heavy
jobs at once, with a runaway test among them, took the desktop down
([the story](../docs/ISSUES_LOG.md#the-test-that-took-the-computer-down)).

The suites are no exception. Each one's first act is its guest step,
`as_a_guest()` in `_qa_support.py` (which `hermetic_seed()` calls):
started by a runner, a suite shares its turn, homes and ceiling; started
any other way — by CI, or by hand in a scratch copy with
`NOTEORG_SCRATCH=1` set, which declares the folder a throwaway — it
settles as a runner would, and without `tools/guest.py` beside it (or in the
repository's `tools/`) it refuses. They were let off once, for "a runner
starts them", which nothing made true; the gate now runs each suite's
opening lines as CI starts them.

No suite trusts the folder it stands in, either. The guards looked for a
notebook beside themselves, while the app opens the folder a
`notebook_location.txt` beside it names — in the owner's checkout, her
own notebook, which `test_data_safety.py` would have deleted (final
audit, round ten). Every suite now refuses beside an app whose
`notebook_location.txt` names a folder, and a seed — `hermetic_seed()`,
and `seed_here()` for the tools that photograph or measure the app —
writes only where the app's own resolver says the app will open, and
only when that is the folder it runs in. The gate stands the checkout in,
with the file naming a stand-in notebook by its path and through
`%USERPROFILE%`, and every opening must refuse with it untouched.

- **One heavy job at a time, enforced.** A runner takes the machine's
  turn: an OS lock on `noteorg-guest.lock` in the temporary folder,
  which the OS frees when the run ends, however it ends. A second run
  waits and says whose turn it is (`machine : waiting for run_tests
  (pid 1234, since 14:02:11)`); after an hour (`NOTEORG_GUEST_WAIT`, in
  seconds) it gives up with exit code 75, BUSY: try again later. What a
  run starts shares its turn, and never waits on its parent. The static
  gates alone (`run_tests.py static`, `pre_push_check.py`) take no turn.
  The Android walk takes it as it starts; the Android build and the
  emulator itself do not, and for them one at a time is still a rule to
  keep by hand.
- **Homes of its own.** `APPDATA`, `LOCALAPPDATA` and `XDG_DATA_HOME`
  name empty folders of the run's own, for it and everything it starts:
  the app run from source reads `%APPDATA%\NoteOrganizer`, where the
  built app kept the owner's notebook until 2026-10-27, and an app that
  starts in an empty folder copies that notebook in. One test did, on
  every Windows run, until the final audit's eighth round. `USERPROFILE`
  is left as it is (git and docker read their settings there), so a
  probe of the built `.exe` still gives it a profile of its own.
- **A ceiling sized to the need.** On Windows a job object holds each
  process to 1,024 MB of committed memory and a run's processes together
  to 2,048 MB, and ends them with the runner. On Linux, RLIMIT_AS holds
  each process to twice that address space, but never more than half of
  what the box has — in the Linux image, half the container's 1,536 MB:
  above the box's memory the kernel's OOM killer comes first, with
  SIGKILL and no footer. The figures are sized to measured runs, not to
  the incident: in a full run (2026-10-29) the largest process took
  135 MB on Windows, 146 MB all together, and 141 MB in the Linux image,
  whose container peaked at 227 MB; `tools/bench.py` at 10,000 styled
  notes, scrolled to the list's end, took 265 MB.
- **Every child has a bound.** Each child process has a timeout, and a
  hang is a named failure — HANG — after which the run goes on.
- **A floor under the disk.** On Windows a run that takes the turn does
  not start with less than 3,072 MB free where it writes (a whole run's
  2,048 MB ceiling paged out, and 1 GB for Windows), and ends itself and
  everything it started if the drive falls below that while it runs
  (exit code 74). A full C: is where Windows deletes its restore points.
- **Other languages go through a door.** A JavaScript file that starts a
  process, and any shell script, under `tools/`, `qa/` or `site/tools/`,
  refuses to start unless a Python runner that settled started it — the
  site's browser walk through `site/tools/check_demo.py` — or, for the
  Store package's test, unless it is inside Windows Sandbox: run by its
  account, from the path the sandbox starts it from, both. The gate
  evaluates that guard for a user of this computer, at the sandbox's
  path and elsewhere, rather than look for the account's name in it; it
  reads the script as PowerShell's own parser does (which runs nothing),
  so nothing runs before the guard, and only the literals' values ever
  reach PowerShell.
- **Nothing outlives a run.** A scratch folder carries a marker naming
  the run that made it, and a later run removes the ones whose run is
  gone — never a folder without the marker. The suites' own temporary
  files (fixed-name zips, `mkdtemp()` folders) go in a folder of the
  run's own. Pictures a story keeps to be looked at go after seven days.
- **Docker's VM keeps what it took.** After a Linux run, `wsl --shutdown`
  hands the VM's memory back to Windows (it held 2.2 GB with no container
  running). It stops every WSL distribution and Docker's engine with
  them, so first check that nothing else is running there (`docker ps`;
  `wsl -l --running`); Docker Desktop starts its engine again when asked.
  The VM's own size is not this repository's: it is set on the machine
  (`.wslconfig`, `memory=`), 2.8 GB here today, and a reinstall resets it
  to half the machine's memory. `docker info --format "{{.MemTotal}}"`
  says what it is.

## Stories: the app walked, not questioned

`py qa/story_note_travels.py` is a different kind of check, and it exists
because of a specific failure. Four user-visible bugs shipped in
`0.73.159` and `0.73.161`; a field test found all four in twenty minutes,
and not one of them was reachable by the suite as it stood — not because
the suite was thin, but because each needed something a question cannot
express:

| What the bug needed | Why no check had it |
|---|---|
| a **restart** between two steps | every check lived in one process |
| a **sequence** (make a code, then open another note, then look) | checks assert a state, not a path |
| a **second visit** to a page | nothing arrived anywhere twice |
| a **what-happens-next** (update, then carry on typing) | the check ended at the update |

A story fixes that by walking one thing a person does, from end to end,
pressing the buttons they press — the note card, `📋 Generate code`, the
dialog's own buttons — with each chapter in **its own process**, so
"close the app and open it again" is real rather than simulated. It
photographs the app's window as it goes (only the window: a picture of
the whole screen took every other open window with it). Every picture —
the stories', `doc_screenshots`', `visual_scenes'` — goes through one
shutter, `_qa_support.photograph`: cut to the window and the primary
screen's work area, and refused, with the program named, when another
program's window lies over it; `-topmost` alone once let an emulator into
nineteen documentation pictures. The pictures are meant to be
looked at: two bugs in this project were invisible in the source and
obvious in a photograph.

Two rules learned writing the first one, both by being burned:

- **Press the button by its whole name.** A loose search for `Import`
  found the sidebar's `📥 Import code` and closed the panel; the story
  then reported that the app had asked nothing. A story that presses the
  wrong button accuses the app of its own mistake.
- **Answer a blocking dialog from inside the wait.** The themed dialog
  waits on a variable, so nothing after the click runs until an answer
  arrives — which is also the only moment the question is on screen to be
  photographed.

A story is only worth its runtime if it would have caught the thing it
was written for, so each of the four bugs was **put back** and the story
walked again: all four turned it red, naming the step that broke. That
is the bar for adding another one.

Stories are slow by nature (a real window per chapter, seconds not
milliseconds), so they are not in `tools/run_tests.py`. Run them before
calling a user-facing feature done. The Actions tab also runs
`story_note_travels` and `story_audit` on demand ("Stories", on Linux,
where both pass as they do on Windows) and keeps their photographs with
the run; `story_look` compares pixels with Windows references and stays
a Windows check.

## Photographs: did a screen change shape while nobody was looking?

`py qa/story_look.py` opens the app on a fixed little notebook,
photographs every scene in its `SCENES` list (thirty-three on 11 November
2026) — the list, the editor, the calendar,
Settings sections, a light theme, and the popups, panels and states that
releases changed — and compares each against the copy in `qa/screens/`. Those
copies are committed, so a change of appearance shows up in a diff like
any other change.

A reference is a claim about what is right, so a release that changes how
something looks retakes them in the same branch, and someone looks at
them. Two releases once did not: the references kept the old date format
and a scrollbar that had gone, and reviewers read them as the app. The
same retake found that a theme name the app no longer knew had left
twelve scenes in the light theme, without anyone choosing it.

It does not say "this is wrong"; it cannot know that. It says **this
changed, and nobody said it would**, which is the honest half a script
can do. Approve a change you asked for with
`py qa/story_look.py --accept`.

Deliberately coarse: each picture is reduced to a small grid before
comparing, so a pixel of text rendering is not a finding while a moved
control is. Two identical runs report 0.0%. Shrinking one heading by
five points reported three screens changed, 6.6–10.9% each, and left the
two it could not affect at 0.0% — which is what "coarse but not blind"
has to look like before the tool is worth running.

## The surface inventory: what every new feature is walked against

The complete list of the app's functionality surfaces. Before a feature
or improvement is built, **every row gets an explicit verdict** in the
interaction pass (see CLAUDE.md, "Cross-feature verification"):
`none` / `touches` / `risky — with the weaving decision`. Walking all of
it is what makes "we thought of everything" checkable rather than felt.
A new surface joins this list the moment it ships.

- **Data & lifecycle:** save/load + `normalize_note` · autosave
  (debounce, flush, note switch, close) · undo/redo · Trash & restore ·
  duplicates · templates · data dir & migrations · the welcome note (a
  first start only; Settings → About brings it back)
- **Editor:** rich text (character styles) · paragraph formatting
  (lists, indent, alignment) · font size/family · tables (grid, cells,
  merges, widths, checkboxes, caption) · checklist · calculator ·
  comments · attachments · emoji picker · find-in-note · word count &
  reading time · Expand toggles · caret/scroll & view restore · spelling
  (the underline and when it is drawn, its right-click menu, the quiet
  rules, Ignore and Add to Windows dictionary)
- **Organization:** sidebar search · sort modes · categories · grouping ·
  pinning · multi-select & bulk bar · note list rendering & scroll guards ·
  the note list's keyboard route (focus ring, ↑/↓ walk, Enter, menu key,
  focus restored across a rebuild) · Custom order (a card dragged, with its
  line, edge scrolling and Escape; Alt+↑/↓) · remembered sort & filter
- **Time:** date field · recurrence · one day of a series opened on its own
  (day mode: its strip, the way to the whole series, the series' date and
  repeat out of sight) · one day held on another date (Move this day, its
  Undo, Reset back to its date) · calendar (view, day colours, day
  markers with their cap, preview) · a day cell's note chips as notes
  (click opens, right-click gives the note's menu, hover previews one) ·
  calendar History register (search incl. override content, year chips,
  collapsible series groups, pagination)
- **In/out:** clipboard in (rich, plain, TSV) · clipboard out (HTML,
  TSV) · share codes · single-note export (HTML, TXT) · backup `.zip`
  export/import · background threading
- **Shell:** theming (both patterns, canvas repaints) · popups & dialogs
  (positioning, multi-monitor) · the toast banner, plain and carrying an
  action (Undo) · keyboard shortcuts · Settings page · statistics ·
  open-note tabs · window sizing · a scaled screen (Sharp text: sizes
  given at 100%, drawn marks, the drawing mode chosen at start) · what
  the app says about itself in `crash_log.txt` (`core/diagnostics`) ·
  About's pages in the browser: the privacy policy (on Google Sites, a
  hand-made copy of `docs/PRIVACY.md` whose promises the app must keep),
  and Feedback as a Store review, shown only once a Store page exists
- **Standing invariants:** plain text is the store · `core/` never
  imports tkinter · the worker thread never touches a widget · offsets
  counted in characters · any-script input · fast on weak machines ·
  the built `.exe` and its notebook folder (the profile's
  `Note Organizer`; `%APPDATA%` before 2026-10-27)

## House rules for new checks

- A new feature's checks land **with the feature**, covering its seams
  with the old features — not after a field test finds the gap.
- **A check this run cannot make prints `SKIP <name>`, never a PASS.**
  A focus Windows would not give, metrics only one platform has, a
  dictionary this machine lacks: `run_tests.py` counts SKIP lines apart
  and names each one, so "all passing" never counts a check nobody made.
- Every new check is **mutation-tested**: break the mechanism it
  guards, watch it fail, then trust it. Old checks go stale silently —
  see the [Issues Log](../docs/ISSUES_LOG.md), "The teeth that had gone
  dull". The runner is `py tools/mutate.py`, and the mutants worth
  keeping go into its catalogue, [tools/mutants.json](../tools/mutants.json): each
  names the checks that must go red, and two entries test the runner
  itself (one mutant that must die, one equivalent that must survive).
  The Actions tab runs the catalogue on demand ("Mutants"). A verdict
  counts **only if the suite ran to completion** — check for the
  script's FAILURES footer, never just grep for FAIL lines: a mutant
  that crashes the import prints no failures at all, and reads as
  "survived nothing" when it really ran nothing (this exact false-clean
  happened here once; the runner refuses it). A mutant only one system
  can kill says so, `"only_on"` with a note why; elsewhere the runner
  names it ELSEWHERE and runs nothing.
- **What a check works out before it judges must fail, not raise.** A
  mutant that makes a helper raise, or empties a list the check indexes,
  ends in a FAIL line and the suite goes on. qa7 worked out its frame
  times outside any guard, qa6 clicked "the second name" in a list of
  names found by the very keys the mutant took away, qa5 looked up a
  note kept aside the mutant never made, and qa1 read a value the app
  makes only when it first shows words beneath the banner; each suite
  stopped halfway, the rest of its checks unrun (the whole catalogue's
  run, 2026-11-10). Find what a check clicks by where it sits, not by
  the property under test; look up with a default, `next(..., None)`;
  read what the app makes late as the app reads it, `getattr` with a
  default.
- **A check aims where its guard alone stands.** A later, wider fix can
  answer the same input first. A word qa1 copied from the middle of an
  indented line stayed unindented by the later line-start rule, and the
  guard the check was written for went untested. A road one system always
  takes first hides another the same way: on Windows the formatted Cut
  takes every Cut, so the list's own Cut runs only when another program
  holds the clipboard, and qa1 now makes that happen. When the later fix
  is a second road to the same promise, not a wider one, the mutant takes
  both roads away and its note says so: the release's whole catalogue
  (2026-11-21) found seven mutants a later fix had quietened: four whose
  checks a new road answered first, two whose promise it now kept as
  well, and the one below. And a mutant replaces the call it means to skip, never puts
  `True or` before it: once the code grew `ask(...) and delete(...)`,
  `True or ask(...) and delete(...)` skipped the delete too (SA04).
- **A swap of `time.sleep` is seen by every thread of the process.** A
  check that counts the code's waits by swapping `time.sleep` for a list's
  `append` counts any other thread's too: test_data_safety's "one try"
  check failed in CI with 2 waits that were the disk watcher's, a thread
  of every run, which also spun while the swap lasted (2026-12-05). The
  runs' own threads pause on their own (`tools/guest.py` waits on an
  `Event`, held by `check_guest.py`); a thread a new check starts does the
  same, or is stopped before the swap.
- **A fixture never sizes itself from a value a mutant can change.** A
  mutant made a long list's chunk a billion rows, and checks that built
  "two chunks' worth" began building two billion: 43 GB, and the owner's
  desktop crashed. Read the size from the code if the check needs it, but
  cap what is built
  ([the story](../docs/ISSUES_LOG.md#the-test-that-took-the-computer-down)).
- **A check a mutant can lead to a question records the question; it
  never waits for one.** The date checks of 0.84.338 left a note with no
  stub on `_themed_dialog`, and under a mutant that left the date out,
  leaving the note asked "Part of this note isn't saved" -- a real modal
  question nobody would answer. The suite stood in front of it for its
  whole ten-minute timeout, and the mutant run behind it with it. Stub
  the dialog for any stretch where a broken app could ask (record the
  title, give the safe answer), and assert the list is empty where no
  question is the promise: the mutant then shows up as one red check.
  The next mutant found an older qa5 check with the same gap, so the
  class gets a net as well: `pin_the_desktop` answers a question still
  waiting after `QUESTION_WAIT_MS` (20 s) with its safe button, names it
  on a `FAIL a question was left waiting` line, and ends the run red.
  That mutant then cost four minutes instead of ten and reached the
  footer. The net is a backstop, not a stub: a check that leans on it
  is slow and red by design.
- **A check that can be decided by how fast the code above it runs is
  measuring the machine.** The sidebar search debounces with
  `after(180, refresh_note_list)`, and a full rebuild puts every card
  and header back correctly — so that timer repairs whatever a surgical
  update got wrong, and a check reading the result afterwards reports it
  as right. It had been doing exactly that for months: qa7's
  "switching notes does NOT rebuild the list" passed because the work
  ahead of it was slow enough for the timer to have always fired
  already. When deleting a note stopped rebuilding the whole list
  (185ms → 31ms) the slack vanished, the timer landed *between* the two
  readings, and the check went red with nothing wrong. Worse, in the
  same window a mutant **survived under load and died when run alone** —
  the timer had rebuilt the list and undone the damage.
  **Settle every timer that can rebuild what you are about to measure,
  and assert that they are settled** (`_flush_autosave()`, cancel
  `_search_debounce_job`), so the reading is about its subject. A check
  that only passes on a fast machine — or only on a slow one — has not
  been written yet.

  The list's scroll has a **third** timer, and it is not a debounce:
  `_restore_list_scroll` stays in force for 400ms and re-applies itself
  at 60, 160 and 360, because a rebuilt list's geometry settles over
  several passes and each one re-clamps the canvas. A `yview_moveto`
  made inside that window is simply put back — measured, with `yview`
  reading bit-for-bit identical before and after the move. The app says
  what beats it: `_list_scrollbar_moved` clears `_list_restore_px`
  because "a deliberate drag beats a rebuild's still-pending restore",
  so a test that positions the view does the same.
- **A note written behind the open editor is brought along, or the
  editor's next save takes the change back.** The editor holds what it
  loaded. A fixture that writes a field into `app.find_note(...)` while
  that note is open leaves the two disagreeing, and whatever saves the
  editor next writes the old value over the new one. qa5's series line
  check wrote a long repeat rule that way and passed for two months;
  on CI's windows-latest (2026-12-25) it read the line as "Every week
  on Tue", one save in that moment having put the old rule back. The
  app's own routes call `_editor_follows_external_change({id})` after
  writing behind the editor, and a fixture does the same. A note that is
  not open in the editor needs nothing.
- **A fixture that does not do what its name says turns a
  measurement into a rumour.** A script studying the note checkboxes
  called `_toggle_note_selected` — which updates the set of selected ids
  — instead of invoking the widget, which is what actually moves a
  checkbox. Every box in the resulting photograph was empty, and a whole
  diagnosis was built on it: pixel measurements, a table of candidate
  colours, a conclusion, and a change to twelve call sites. All of it
  wrong, and none of it visibly wrong. **Assert the state you set up**,
  in the fixture, before measuring anything from it: one line checking
  that a box really is ticked would have caught it before the first
  number was written down.

  A quieter instance of the same rule: a fixture can be *accidentally
  indistinguishable* from what it is meant to contrast with. The bulk
  category checks seed notes and then move them, and the undo is supposed
  to put each note's `updated` stamp back — but notes created a moment
  earlier carry a stamp equal to the change's own, to the second, so the
  mutant that removed the restore entirely changed nothing the suite could
  see. The fixture now seeds an explicit **old** stamp and checks that it
  did. Where a check compares a value before and after, make sure the
  fixture's value could not have been the answer by coincidence.
- **If the point is that the app ASKED for something, look for the
  request, not the result.** A check that the checklist undo persists
  reached disk by calling `_flush_autosave()` — which saves whatever the
  editor holds whether anything asked it to or not — so removing the
  undo's own `_schedule_autosave()` changed nothing it could see. The
  check now looks for the queued job. A forcing call in a check proves the
  forcing call works.

  **This one recurred, which is why it is worth re-reading before writing
  any save check.** The new "a pasted date is saved" check called
  `_flush_autosave()` and then read the store — and survived the mutant
  that removed the paste's save binding outright. Identical shape, six
  rules further down the same page, written by someone who had read it.
  It now asserts the queued job AND, separately, waits for the app's own
  timer to put the value in the store; the mutant kills both.
- **A check that counts on an action CREATING something assumes no timer
  beat it to it.** "...the overtyped note really was saved" proved the
  save by watching `len(app.notes)` go up by one — true only while the
  500ms autosave has not already created the note, in which case the
  explicit save merely updates and the count never moves. Green on a
  developer machine, red on CI. Prove the outcome by **identity** — the
  note the editor points at, and its stored content — so create and
  update both satisfy it and only a real failure does not.

  Two things that came with it. A slow machine is reproducible: pause
  long enough for the timer to fire and the red appears locally, which is
  how the diagnosis was confirmed instead of guessed. And a mutant that
  aborts the script before the check runs is **not** a surviving mutant —
  a 2-second run with one unrelated failure means the suite never reached
  the line. Read the timing and the failure count, not just the absence
  of the name.
- **"A timer is pending" is a fact about a MOMENT, and the moment can pass
  inside your own `update()`.** Four checks asserted a save had been asked
  for by reading `_autosave_job is not None`. Between the action and the
  read sits an `app.update()`, and on a loaded runner that can outlast the
  500ms debounce: the timer fires, the job is cleared, and the check
  reports a missing request about an app that made one. One of them went
  red on CI while passing here three times running. **Ask for "pending OR
  already fired"** — both answer the promise, and together they cannot be
  decided by speed. Proved rather than argued: pausing past the debounce
  turns the old form red on an unmodified app.

  Two traps met while fixing it, both worth knowing. **Replacing
  `_schedule_autosave` on the instance catches nothing** — every binding
  captured the bound method when it was bound, long before, so they still
  call the original. What the timer captures at SCHEDULE time is
  `_autosave_now`, so that is the one to replace, and it has to be
  replaced before the action. And **clear any pending save first, and
  assert it is clear**: without that the check passes on a job left over
  from something earlier in the same script, which is exactly how one of
  these survived the mutant that deleted the binding it guards.
- **A leak is what every batch adds — and a pointer at rest is an
  input.** qa6 counted Tcl commands across thirty redraws of Recently
  deleted, and a CI runner read nine more, on two pull requests. The
  first answer — a second batch, after one that absorbs one-time work,
  naming the kinds that grew — named them the next time: one window,
  three frames, four labels and the window's own close command, which
  is one Recently deleted row's hover preview. On a headless display the
  pointer rests where the display put it; on that runner it rested over
  a row, and the preview opened inside the counted batch. The local Linux
  image could not show it: there, a row drawn under a pointer at rest
  opens nothing (measured, with the pointer warped onto a row).

  One helper now counts for every check of this kind,
  `leaves_nothing_behind` in `_qa_support.py`: three batches, waiting
  timers left out, and the smaller of the two growths decides. A leak
  grows in both; something that opens once can land between two counts
  at most. Four scripts had counted this four ways, and qa9's left out
  commands ending in `callit`, a name tkinter no longer gives a timer's
  command — it names it after the callback. Proved both ways: the old
  form fails on a preview opened at the end of its counted batch exactly
  as CI did (`!label +4, !frame +3, destroy +1, !toplevel +1`) and the
  new one passes it at either count, while a handler bound on the window
  at every redraw fails all seven checks, as `<lambda>` growing in both
  batches.
- **A background worker can finish before the line after it.**
  `import_data()` and `export_data()` start a worker and poll once on
  their way out. A CI runner finished qa3's tiny backup before that poll,
  so the merge ran inside `import_data()`, and the check meant to close on
  an unmerged import had none to close on. Joining every worker before
  the call returns emulates that runner: the old checks failed exactly as
  in CI, the export panel's with them. A check that needs work still in
  flight holds off what would finish it (here the poll); a check about
  what the app showed records the call (the panel's `place`), not the
  screen after an `update()`. Wave 6's export checks forgot it and failed
  one run in three, as a crash or a red fixture: they start their exports
  through `_fx_start_export`, which holds that first poll. A check about work still running when the
  close stops waiting holds the worker itself: qa3 wraps its file in a
  reader that waits for the stop before reading (`_Held`), a huge file
  without one. A real 600 MB file would make the check a race against the
  machine's disk, and the run slow.
- **A job attribute answers only for the timer it tracks — ask Tcl which
  timers wait.** A held-BackSpace check went red on the Linux runner
  alone: an autosave fired between two presses and split the run the
  check measured. Its fixture had cancelled the pending save and asserted
  `_autosave_job is None` — true, while another save waited. The app's
  callback cleared its own job on entry, so every direct
  `_autosave_now()` in these scripts left a timer running untracked, and
  each one, firing, untracked the next: 28 in one qa1 run, counted by
  wrapping `after`. The app cancels now instead of forgetting; a check
  that needs no timer waiting asks `waiting_timers(app, name)` from
  `_qa_support`, which reads Tcl's own `after info`, and **never sets a
  job to None without cancelling its timer** —
  `_cancel_pending_autosave()` does both.

  Two more things from the same hunt. **A burst of keys is not a
  pause**: a check about a run of keys holds the autosave for the burst
  (`_nd_burst` in qa1), because the check's own slowness between presses
  is not the person's, and a pause gets an explicit check of its own.
  And **a check's output folder is its own**: the bulk export names its
  files after what the folder already holds, and a fixed `qa_export_out`
  filled by an earlier run in the same place turned the second run red —
  it is a fresh `mkdtemp` now. Both flakes reproduced on demand before
  either was fixed: a 0.7s wait between the presses, and three runs in
  one folder.
- **Never decide from `focus_get()` whether something has the keyboard.**
  It answers `None` whenever the process does not own the desktop
  foreground — already measured here on the Ctrl+F checks, and true of a
  real window for a moment after any other program comes to the front. A
  guard reading `focus_get() is None` as "nothing has the keyboard" fires
  in exactly the case where something does: the note list's focus restore
  shipped that way and could pull the keyboard out of the title box mid
  typing. **Record what happened as it happens** — a `<FocusIn>` /
  `<FocusOut>` pair on the widgets that can hold it — and read the record.

  Two things that made this hard to see, both worth copying. The first
  probe ran with the foreground held, so it exercised the safe branch and
  proved nothing; forcing `focus_get` to answer `None` is what reproduced
  it. And the check compared the focused widget against a list of cards
  captured BEFORE the rebuild — which destroyed them — so `where in cards`
  was False for the new card that now held the keyboard, and the check
  passed while the theft happened. Ask by a marker on the widget, never by
  identity against something the code under test is about to replace.
- **A photograph of a focus ring is a photograph of the desktop foreground.**
  Tk draws a widget's `highlightcolor` only while its toplevel really owns
  the foreground, so `focus_set()` on a card records the focus and draws
  nothing if another process is in front. `story_look` ran PowerShell
  between scenes to make each grab (the shutter is in-process now,
  `_qa_support.photograph`), and that process could hold the
  foreground when the next scene started — so the focus-ring scene lost its
  ring about one run in three, 0.6% apart, reported as a change of shape.
  It passed often enough that the first sighting was written down as
  "observed, not diagnosed" and the next re-run went green — which is how
  a flake gets a second life. The fix is `focus_force()` on the window
  **before** `focus_set()` on the
  card; the other order moves the focus off the card and loses the ring
  every time, turning the flake into a certainty. Found by opening the
  failing picture beside the reference — the ring was simply not there.

  A ring can also be missing with the foreground held: **Windows draws no
  focus colour round a label**, only its resting one. Tk said the keyboard
  was on an emoji, `highlightcolor` was the ring's, and the photograph of
  scene 25 showed nothing. So a check asks for the ring in both border
  colours (qa1's emoji check), and it reads them after an `update()`: Tk
  can report the focus before it has delivered the `<FocusIn>` that paints.
- **A `Toplevel` parented to a widget JOINS that widget's tree, and on a
  headless display the pointer never moves.** A hover preview created as
  `tk.Toplevel(row)` appears in `row.winfo_children()`, so it lands inside
  the panel the row belongs to — where a theme sweep, the wheel binding
  and any check counting what is on screen all meet it. qa3 counts the
  trash rows by walking the panel, and CI went red on two pull requests
  while the same script passed on a desktop and on the local Linux image:
  on a headless display the pointer sits still over whatever gets drawn
  under it, so one row's preview opened every run and was counted as an
  extra row. On a desktop the pointer is somewhere else and it never
  happened once. **Parent a floating window to `winfo_toplevel()`**, and
  when a check looks for one, find it by being NEW rather than by being a
  child of the thing it describes.
- **On a desktop the pointer moves, and a hover preview listens to it.**
  The calendar's previews hide on `<Motion>` and `<Leave>`, and qa2 opens
  one by call and then reads it back. With the owner's mouse moving over
  the window while the suite ran, the preview was gone before it was read
  in two runs of five; a generated `<Leave>` takes it down every time. A
  check that opens a preview by call first takes the widget's pointer
  bindings away with `ignore_pointer`, and gives them back after.

  The second half is the part worth carrying: *"it passes on my machine
  and on my own Linux image"* is not the same claim as *"it passes"*. The
  pointer's resting position is a hidden input, and it is the one input a
  developer's machine can never reproduce.
- **`winfo_ismapped()` is False for a moment after packing, and code that
  asks it will skip the widget you just packed.** `toggle_settings_panel`
  hid whichever section was showing by looping over the panels and
  unpacking the mapped one. Called straight after `show_settings_page()`
  with no `update()` between, the previous section was packed but not yet
  mapped, the loop skipped it, and BOTH sections ended up on screen — a
  reference photograph came out with Recently deleted stacked under a nav
  reading Templates. This rule once said a person never hits it, because a
  click always arrives after Tk has drawn. A person did, through the other
  half of the same answer: Tk also says "not mapped" for as long as a
  widget's PAGE is hidden, so a note opened from the Calendar found the last
  note's Restore previous still in place (0.82.233). The app asks
  `_is_placed()` for every show/hide decision now, and
  `tools/check_one_definition.py` fails on a new `winfo_ismapped()` outside
  the three functions that mean the screen. In a CHECK, reading
  `winfo_ismapped` still answers "is it on the screen", which is sometimes
  the question — but **put an `update()` between showing a thing and
  asserting what is drawn**. And look at a reference picture as the thing
  its name says: scenes 04 and 05 of `story_look` had shown two stacked
  sections since their first reference, accepted five times. Sibling of
  the chip that looked clickable, in the Issues Log.
- **A check about an ABSENCE must name the thing that would actually be
  there.** `check('the comments box is deliberately not persisted',
  'comments_expanded' not in NO.load_settings())` could never have failed:
  the key the helper would write is `editor_comments_expanded`, and
  `comments_expanded` was never a candidate for it. The check asserted the
  absence of a name nothing would ever create, and stayed green straight
  through the change that made the box persist — which is how it was found,
  rather than by anyone reading it. Sibling of the rule that a probe whose
  finding is an absence needs a control producing the presence: here the
  control would have been writing the key and watching the check go red.
- **`_qa_click` cannot press a `tk.Button`.** It fires `<Button-1>`, and a
  button runs its command from `<ButtonRelease-1>` — which is why this file
  presses buttons with `.invoke()` in eighty-odd places. Measured while
  writing the share-panel checks: a bare release does not reach it either,
  nor does a generated press+release. Half an hour went into diagnosing an
  app bug that was the wrong tool. Generated clicks are for widgets that
  bind `<Button-1>` themselves (labels, canvases, list rows); a real button
  gets `.invoke()`.
- **A paste does not replace the selection on X11.** Tk's Entry paste
  deletes the selected text only on non-X11 platforms; on X11 it inserts at
  the caret and leaves the selection in place. A check that did
  `select_range(0, 'end')` then `<<Paste>>` passed on Windows and failed on
  the Linux image with the field holding both values. The app ships on
  Windows, so this is the test's problem and not the product's — clear the
  field with `delete(0, 'end')` when what is being checked is what landed,
  and reach for the selection only when the selection itself is the subject.
- **A length is a weaker question than the content, and a cap makes the
  two look alike.** A new check for the title's paste cap read
  `len(title.get()) == TITLE_MAX_LEN` after pasting something far too
  long. It survived two mutants: with the bug present the field held the
  placeholder `Note title...` plus `TITLE_MAX_LEN - 13` q's, which is
  `TITLE_MAX_LEN` characters exactly. The right length, and the first
  thirteen characters were somebody else's text. Anywhere a limit clips
  the result, the size is the one property the bug preserves — assert what
  the field HOLDS (`get() == 'q' * CAP`), not how much of it there is.
  Sibling of the count that was satisfied by the wrong answer of the same
  size, two rules above.
- **Reach the widget the user reaches, not the handler behind it.** qa1
  had covered pasting an over-long title since the cap shipped — by
  calling `app._on_title_paste()` directly, on a field it had emptied
  first. Both of those made it pass while the real route was broken: a
  right-click Paste arrives as `event_generate("<<Paste>>")` on a field
  that still holds its placeholder, and the pasted text landed glued to
  the hint text. A check that calls the handler proves the handler. Where
  a binding, a placeholder, a validator or a menu sits between the user
  and the function, drive the outermost thing the app itself drives —
  here, the same virtual event the app's own menu sends.
- **The note list is a drawing, drawn a screenful at a time.** Three
  things every check about the list has to know.

  A card has no widgets to read. Ask the app what it drew:
  `_card_view(id)` (texts, fills, ring, tick, where it stands),
  `_header_view(cat)`, `_card_order()` (screen order), `_card_point(id)`
  (where a click on it lands, for a real `<Button-1>` on `app.canvas`).
  Whether a card was *redrawn* is the identity of its canvas items —
  `_note_cards[id]['items']['bg']` — which a move keeps and a redraw
  replaces, as a widget's path used to.

  A card beyond the first `LIST_FIRST_DRAW` rows does not exist until the
  view comes near it: a check about such a card draws it first, the way
  scrolling would (`_draw_list_rows` until it is there), and says so.
  Whether a note lands in the first screenful can hinge on the second its
  fixture was made in, because Recently updated sorts by that stamp — one
  of qa1's checks passed a run and failed the next on exactly that.

  And the ring's colour means two things (the text colour where the list
  holds the keyboard, accent for the open note), so a check about "the
  open note is highlighted" first forces the keyboard somewhere else. Two
  older checks asked for the ring's *thickness* — two pixels, which every
  card has — and could not fail at all. A property every candidate shares
  cannot tell them apart.

  And a check about where the list is scrolled sets where it starts. A
  rebuild keeps the place in pixels and holds it for 0.4 s, and the next
  rebuild inside that window carries the same target forward: qa1's
  scroll guards passed for weeks because the list happened to be at the
  top when they began, and failed together the day a check far above them
  (Show all bringing a card into sight, 2026-11-03) left it 33 px down.
  They now start from the top with no restore in force.
- **A widget clipped by its window still reports its full height.** The
  check for the window's smallest size first asked whether the note
  list's `winfo_height()` could hold a card, and passed at the old,
  broken 500x400: pack had given the list its requested 354px, running
  past the bottom of the window, while the New Note button was drawn
  over the card. The mutant restoring the old minimum survived it. What
  shows is a question about where things ARE: compare screen
  coordinates (`winfo_rooty()` + height) against the window's edge and
  the next widget's top.
- **A window is only as big as its screen lets it be.** Tk caps a window
  at the size of its screen, in silence, and the Windows CI runner's
  screen is smaller than the windows the checks ask for. qa4's check that
  the calendar takes its width step across 1150 pixels asked for a
  1200-pixel window, got the screen's 1024 and read "wide None, narrow
  None" in CI while passing on every machine it had been run on; three of
  qa9's resize checks would have followed it. `pin_the_desktop` now lifts
  the cap for every app the suite builds, so a window takes the size a
  check asks for whatever screen it runs on. A check whose subject is a
  size should still print the size the window actually got.
- **CI's Linux machine runs with the mirror's fonts, not its own.** The
  runner image carries a colour emoji font that the local mirror
  (`tools/linux-ci`) does not, and Tk 8.6 measures its glyphs hundreds of
  pixels wide: the calendar's day markers, drawn in "Segoe UI Emoji",
  which Linux resolves to that font, overflowed every day, and eleven of
  qa7's checks went red in CI while passing in the mirror. Installing the
  font in a throwaway mirror reproduced all eleven. The workflow removes
  it before the suite and prints what is left; a check that passes in the
  mirror and fails on the runner is a difference between the two machines
  until shown otherwise.
- **A red that loses its name costs a day, so the runner writes it down.**
  `tools/run_tests.py` saves a failing run's whole output to
  `%TEMP%/notesorg-failure-<label>.txt` (or the folder `NOTEORG_FAILURE_DIR`
  names: `mutate.py` gives each mutant one of its own, so two runs never
  read each other's) and prints the path — the terminal
  shows a summary, and a summary is what a piped `tail` throws away. The
  static gates had this and the qa half did not, which is how a rare qa3
  red during a full run went undiagnosed: the names scrolled past, the
  next run was green, and there was nothing left to read. **When a check
  goes red, open that file before re-running anything.** Re-running is
  how a flake escapes.
- **Every app a check builds answers its own dialogs, before it handles
  one event.** The startup notice is scheduled 250ms after the window and
  blocks until someone presses OK; nobody does in a test. qa1 built three
  fresh apps that answered nothing, and was lucky for months that there
  was nothing to announce — until a fixture's note filed under a category
  the settings never had ('Zeta') met a fix that now brings such a
  category back and says so. The script hung for ten minutes, and the
  runner, which did not survive a timeout, never ran the eight suites
  after it. qa8 does it right in all twelve places:
  `app.show_info = lambda *a, **k: True` on the line after the constructor.
  A hang is reported now as that script's failure, with its last printed
  lines, and the run goes on. And a check that COUNTS what a new app says
  lets the app's own announcement have its turn first: qa5 counted the
  notices of an app built a moment earlier, and on a CI runner that built
  the app quickly the 250 ms timer landed inside the counting and added
  one. `waiting_timers(app, 'announce_startup_changes')` says when
  it has run.
- **Assert the app's DECISION, not the arrival, wherever the promise is
  about focus.** `focus_get()` needs the process to own the desktop
  foreground, which a test run never does; measured, it answers 100/100
  when the window happens to hold it and nothing at all when it does not.
  So a check that polls it reports a false red about an app that placed
  the focus correctly. Wrap `tk.Misc.focus_set`, record which widget was
  asked for, and assert that — synchronously, and it cannot flake. The
  table-insert check has done this since C11b; the Ctrl+F one was the
  sibling it was never applied to.

  Keep the waiting helpers for what they are genuinely for: establishing
  a precondition before generating a real keystroke, where the focus must
  actually have arrived. There, force it with `take_focus` and assert it
  took — do not assert an arrival nobody forced.
- **For a change that is about how something LOOKS, take the picture.** The
  measurement for C-6 said the sweeping cleanup button was "quieter" than
  its neighbour — a different fill, a smaller font. The photograph said it
  did not read as a button at all: it blended into the panel behind it. The
  numbers were right and the conclusion they supported was too small, so
  the fix moved the size and padding as well as the colour. A before/after
  pair costs one scratch script (stage the panel, `ImageGrab` the window)
  and the "before" is taken by putting the old code back in a `finally`,
  exactly as a mutant runner does.

  Reading back a colour option is not taking the picture either. The
  checklist's ring passed a check of its row's `highlightbackground` and
  came out grey on screen: while the keyboard is inside a frame, Tk paints
  its border in `highlightcolor`. A check of an option proves what was
  asked for; where the toolkit picks between two options, check both
  (`ring_mismatches` in `_qa_support.py` does, for bordered frames).
- **When a check's finding is an ABSENCE, it needs a control that produces
  the presence.** "I generated an Escape and the popup did not close" is
  equally consistent with the bug and with a harness that cannot deliver
  the key — and Tk delivers a generated keypress to the FOCUS window, not
  to the widget it was aimed at, which is why `fire()` refuses keyboard
  sequences outright. The probe that established C-7 forced the focus
  *inside* the popup and watched Escape close it; that one reading is what
  makes the silence a fact about focus rather than about the probe. Without
  it the file is a rumour with a conclusion attached.
- **An undo's guard is checked against the state its own action produced.**
  The day-clear undo first asked "is what is there now equal to what I am
  about to restore?", which catches a second click on the toast and nothing
  else — a marker chosen by hand in the seconds since is not equal, so the
  undo overwrote it. The clear left the slot **empty**, so an empty slot is
  the only state the offer fits. When writing checks for an undo, include
  the case where someone put something else there in between; it is one of
  the five questions in CLAUDE.md's quality bar, and it is the one that
  finds this.
- **Prove an undo on the screen as well as in the store.** A check that
  reads the calendar cell's own background is what stops a version which
  repairs the data and forgets to repaint. Asserting the model alone passes
  a half-done fix.
- **A check that asserts a COUNT is satisfied by any wrong answer of the
  same size.** Inverting the retention window's comparison still left one
  doomed entry in a two-entry fixture — the other one — so a check reading
  "1 note older than 7 days" passed over a mechanism that had been turned
  inside out. Assert *which*, not how many, wherever identity is the point.
  And pick fixture values that can only be explained one way: a note
  deleted a day ago sits exactly on the one-day boundary and reads as
  expired whether or not the clamp works, while twelve hours tells the two
  apart. Three of that block's ten checks were satisfied by a boundary
  coincidence like this one.
- **Read a number from the label that shows it, never as a digit somewhere
  on the screen.** qa6 checked Statistics by looking for "4" in any of the
  panel's texts, and on 4 October found it in "Using Note Organizer since
  04.10.2026": red on the fourth, the fourteenth and the twenty-fourth of
  every month, in local time on a developer's machine and in UTC on CI.
  The "2" it waited for was always there too, in the year. Statistics'
  numbers are read through `stats_pairs()`, as the number under its
  caption.
- **Never read a verdict out of output that can be truncated without
  saying so.** `tools/run_tests.py` prints the first eight failing checks.
  Two live mutants read as survivors because the checks they broke were the
  ninth and later: the names the runner searched for were never printed,
  and a tool whose whole job is to say "this check has teeth" said the
  opposite of the truth. Pass `--all-failures` when a script is reading the
  output, and treat a list you can see was cut as no answer at all.
- **A mutant that leaves no visible damage is telling you where the damage
  really is.** Removing the checklist undo's identity guard left the other
  note's list untouched, because the insert goes into the captured list,
  which is orphaned once the editor moves on. Nothing is corrupted; what
  is wrong is the status line claiming the item was put back. Before
  rewriting a mutant, ask what the broken code actually does — the answer
  names the check that was missing.
- **Never hold a widget across something that rebuilds.** A reference
  found before a resize, a theme switch or a note-list refresh can name
  a widget that no longer exists by the time it is used, and Tk answers
  "bad window path name" — which **kills the script** rather than
  failing a check, and a dead script reports no failures at all. qa6
  held a Statistics chip across `app.geometry(...)`; the panel was then
  destroyed and rebuilt on every list refresh while Settings was open
  (it updates in place since 0.83.335, and still rebuilds on a palette or
  category change), so the reference was a coin toss. It had always been one, and only began
  landing wrong when gating that redraw on whether Settings is open
  moved WHEN the rebuild happens: two runs in four on Linux, none on
  Windows, none at all before the change. **Find it again immediately
  before using it**, and never index `find_all(...)[0]` without
  asserting there is something there.
- **Say out loud what the check needs to be true, or it will one day be
  true of nothing.** The same scroll check asserted that a delete does
  not move the list — with twelve cards in a tall window there was
  nothing to scroll, `canvasy(0)` was 0 before and after, and it passed
  on a tautology. It went red on CI, where the geometry differs, and the
  red was right twice over: the list did scroll there, and the check had
  also been scrolled to the BOTTOM, where removing a card must move the
  view. It now asserts that the list is long enough to scroll and that
  the view is away from the top *before* it measures anything. Reproduce
  a CI-only failure locally before fixing it — `py tools/linux_ci.py` is
  one command, and the Linux image showed both faults in ten seconds.
- **A surviving mutant is a question, not a verdict.** When a promise is
  held by two independent mechanisms, breaking one leaves the check
  green — and the honest reading is "I broke the wrong thing", not "the
  check is dead". The delete toast's *no second copy on a second click*
  took three simultaneous edits to make fail: the toast forgetting its
  offer, `_hide_toast` forgetting it again, and the restore taking its
  entry out of the trash. Two wrong guesses came first, and both would
  have read as a dead check to anyone who stopped at the first.
- Windows-specific pixel checks assert on `sys.platform == 'win32'`
  only (fonts differ on Xvfb), and the Windows CI job is what makes
  them bite remotely — never delete the assertion, aim it.
- Timing-sensitive measurements wait for the **promised state** (five
  consecutive reads inside the asserted band, with a hard cap), never
  for generic stability or a fixed window — the app's view-restore
  choreography re-pins on timers up to 360ms, and "any stable value"
  can certify the pause between a late yank and the re-pin that
  corrects it (the push-down check flaked exactly that way, twice
  settled wrongly before this pattern). A real regression parks
  outside the band, the band is never entered, and the cap expires
  into a hard failure — prove that asymmetry under the mutant before
  trusting the check.
- The promise's **preconditions are content-addressed and asserted**,
  never assumed from a fraction: `yview_moveto(0.3)` lands on a
  different LINE per font metric (on the CI's Xvfb fonts, eight tall
  grids kept it inside line 1 — above the edit the check was about, so
  its +1 promise didn't even apply and the app was right to "fail" it).
  Scroll to an index (`yview('15.0')`), settle, then `check()` the
  precondition itself with its numbers in the message.
- The promise's **baseline settles first** (qa1's `settled()` helper:
  one value held for 500ms straight — longer than any restore timer —
  capped). The push-down check failed a *fourth* time with its
  promised-state wait already in place, because the baseline it
  promised `+1` against had been read mid-settle; a promise measured
  against a moving reference targets the wrong value no matter how
  well the wait afterwards is built. Failure messages carry the
  expected and landed values, so the next red names its mechanism.
- **Tk hands back the sequences it NORMALISED, not the ones you bound.**
  `bind("<Return>")` reads back from `widget.bind()` as `<Key-Return>`;
  `<space>` as `<Key-space>`; `<Shift-F10>` as `<Shift-Key-F10>`. A check
  that asks a widget what it binds and compares against the binding
  spelling matches nothing and reads as "everything is unnamed". The
  qa6 check that requires every key a note card binds to appear on the
  shortcuts page caught its own version of this on its first run, which
  is the argument for asking the widget rather than a hand-written list.
- **A cap in CHARACTERS is not a width.** `preview_src[:40]`,
  `_truncate(title, 42)` and friends keep a string short; they do not
  keep it inside a box. Forty narrow characters fit where forty wide
  ones do not, so a 39-character body still ran off the edge of a note
  card. Where a label is stretched by its parent (`fill="x"`), the only
  number that cannot disagree with the layout is the label's own width —
  `_wrap_to_own_width`. Where a label sizes itself (`side="left"` with
  no fill, inside a popup that grows), that helper is the wrong tool and
  its docstring says so.
- **`anchor` places the block, `justify` places the lines inside it.**
  A single-line Label looks identical either way, so `justify` is
  invisible until something makes the text wrap — and then Tk CENTRES
  the second line by default, with `anchor="w"` doing nothing about it.
  Any change that introduces wrapping has to set `justify="left"` in the
  same edit. Found in a photograph; unreachable by reading.
- **A "bless what is on screen" tool must bless only what CHANGED.**
  `story_look --accept` copied every picture it had just taken, and a
  PNG re-encoded from identical pixels is a different file — so
  accepting one new scene rewrote all sixteen references and put fifteen
  binary blobs into a commit about something else. Comparing the bytes
  does not fix it, for the same reason. It now blesses exactly what the
  report calls changed, from one shared threshold, so "accepted" and
  "CHANGED" cannot disagree.
- A failure gets a **permanent fix, at the root of its class**: when a
  check fails without a real regression, the check's *strategy* is
  wrong — fix the strategy, sweep the suite for every sibling using
  the same strategy, and record the lesson here. After the fix, the
  check may fail only when the promised behaviour is actually broken.
- **A path-based check asserts the invariant, not a fixed result** —
  the suite runs on Windows AND Linux, and the same string is a
  different path on each: `"C:\\x"` is a drive path on Windows but a
  plain (contained) filename on Linux, `\` separates only on Windows.
  A guard check must assert what's true on both — "never raises, and
  never returns a path outside the folder" — not "returns None for this
  specific input", which passed on Windows and went red on Linux CI.
  Use a value that escapes on every platform (a forward-slash
  `../../x`, or `os.path.relpath` to a sibling) when you need a
  guaranteed-None case.
- **Where a safety net masks the mechanism, assert the mechanism.** A
  fallback that repairs the symptom makes behaviour checks lie: the
  theming straggler pass repainted an UNTRACKED frame's fill, and the
  stock dark/light themes share an accent hex, so a both-themes
  behaviour check stayed green with the tracking deleted. Such a check
  asserts the registration itself (membership in `themed_widgets`)
  alongside the behaviour — and distrust any palette pair sharing a
  hex: it can vouch for nothing. The full story:
  ["The safety net that hid the missing mechanism"](../docs/ISSUES_LOG.md#the-safety-net-that-hid-the-missing-mechanism).
- **Prefer recording the synchronous call over reading asynchronous
  state back.** Polling (below) tames async reads, but when the
  promise IS the decision — which button got `focus_set`, whether the
  view snapshot existed when render ran, in what ORDER capture and
  teardown happened — wrap the method, record the call, assert the
  record. Deterministic under any load, and it can pin ordering, which
  no amount of polling the end state can (qa6's dialog-focus recorder,
  qa1's capture-before-teardown spy).
- **A stale artifact in the system temp dir can green a check.** The
  OS temp outlives runs: a zip left by a PREVIOUS run satisfied
  "export produced a file" with the export's move-into-place step
  deleted. Delete (or uniquely name) every temp-path artifact BEFORE
  the action that is supposed to create it.
- **Never hand Tcl's text search an astral needle.** `search` with
  `-nocase` and a non-BMP character (any emoji) SEGFAULTS Linux Tk 8.6
  outright — no FAIL line, no footer, a dead process whose buffered
  stdout also lies about where it died (see below). The app
  pre-screens: astral queries scan in Python and convert offsets with
  `_tk_col`. A check that needs to find emoji goes through the app's
  find model, never through a raw `text.search()` call.
- **A crashed run's last printed PASS is not where it died.** Piped
  stdout is block-buffered on Linux, so a segfault throws away up to a
  buffer's worth of already-printed lines — the CI log's last PASS
  once pointed ~200 checks before the real crash site. Bisect crashes
  in the Linux image (`py tools/linux_ci.py`, which sets
  `PYTHONUNBUFFERED=1` in the container); trust exit codes
  and the FAILURES footer, never the visible tail of a dead process.
  `tools/run_tests.py` sets `PYTHONUNBUFFERED` for every script it runs,
  so a local run's tail is honest — that is what located the qa1 hang
  above to its line.
- **Force a precondition; read back only a promise.** The two focus
  helpers are not interchangeable, and using the waiting one where the
  forcing one belongs is a false-red generator: a bounded poll on an
  asynchronous focus read times out on a loaded machine and reports a
  red about an app that did exactly the right thing. Ask which the line
  is. "The test needs the caret in this field before it types" is a
  PRECONDITION — force it (take_focus / _take_focus). "Ctrl+F puts the
  focus in the find entry" is a PROMISE — poll for it. And where the
  promise IS the app's own synchronous decision, do not poll at all:
  wrap the method, record the call, assert the record (qa1's cell
  editor records focus_set, which cannot flake under any load). This
  cost the suite a red whose name was lost for a day
  (COVERAGE_LEDGER C11b) and two more in qa6 the day it was found. qa7's
  keyboard walk was the fourth: seven checks that passed, failed and
  passed again on the same code minutes apart, whenever someone was
  using the PC during the run. Its "Up on the first card stays put" is
  an ABSENCE, so it records the handler's decision instead of polling —
  a poll there answers yes before a wrong move could land.
- **A recorded focus check starts with nothing pending.** A part of the
  window put away while it holds the keyboard hands it on once Tk says
  the part was unmapped (`_part_put_away`), and under CI's X server that
  word can arrive seconds late. qa6 left Duplicates with the keyboard on
  one of its boxes, opened the template editor, and the late hand-on
  landed inside the next press's record: its last focus_set was a Settings
  entry, not the box the press drew (PR #358, 2026-12-18; passing on every
  run before it). Before a section change that a recorded focus check
  follows, put the keyboard where a person's would be, on the entry
  chosen, so nothing is put away holding it.
- **Focus is asynchronous both ways** — granting AND clearing. A check
  about where the app put the focus polls for the promised holder
  (qa1's `focus_settles_on`, the assert-only twin of `take_focus` —
  which FORCES focus and must never wrap an assertion about the app's
  own placement, or the check turns tautological), and a check about
  focus being cleared polls for it leaving (qa6's `_focus_leaves`).
  A bare `focus_get() is widget` assert reads the old focus now and
  then, even in solo runs — that flake blocked a release cut once.
- **Never generate a POINTER event on a widget that has no native
  window.** Tk silently DISCARDS one aimed at it — and not just
  `<Button-1>`: press, release, `<B1-Motion>`, `<MouseWheel>`,
  `<Enter>`/`<Leave>` are all delivered to the window named in the
  event, so every one of them fails the same way — no error, no return
  value, the binding just never runs and every assertion after it is
  about state nothing was asked to change. A widget gets that window
  when it is first mapped, so a freshly built popup, a rebuilt row, or
  one the app has hidden is precisely the case that swallows the
  event. And popups *do* get hidden here: they are `-topmost` by
  design, so a heartbeat withdraws them whenever another program holds
  the Windows foreground — which a test process never owns, the
  terminal that launched it does. `chip.event_generate('<Button-1>')`
  was therefore asking "did the 300 ms watch tick land before my
  click?", and qa2's 3-marker cap check answered by luck for weeks:
  measured mid-run, all five chips still read `highlightthickness=0`,
  not one click delivered. Go through
  [`_qa_support.py`](_qa_support.py): `_qa_pin(NO)` once at the top
  makes popup visibility independent of the OS foreground (qa1 still
  covers the real hide/restore by driving `_popup_watch_step()` with
  both answers stubbed), and `_qa_fire(w, seq, **kw)` — with
  `_qa_click(w)` as its `<Button-1>` shorthand — asks `winfo_id()`
  first, which *creates* the window rather than waiting for one.
  KEYBOARD events are the deliberate exception, not an oversight: Tk
  hands a generated key event to whatever holds the FOCUS, wherever it
  was aimed, so `winfo_id()` on the target repairs nothing there and
  `fire()` refuses them loudly — a key event stays on raw
  `event_generate` behind the focus discipline documented below
  (take_focus / focus_settles_on / generate-and-poll); a `<<virtual>>`
  event, by contrast, is window-delivered like a pointer event and may
  go through `fire()`. Do not gate on
  `winfo_ismapped()`/`winfo_viewable()`: both read 0 for a widget
  scrolled out of a canvas and for a withdrawn-but-once-mapped popup,
  and both of those receive events perfectly well — gating on them
  refused qa6's category swatch, which simply sits below the fold of a
  scrolling panel. Delivery is what the helper guarantees; whether a
  human could have reached the widget where it sits is a separate
  question a check asserts for itself. (One place stays raw on
  purpose: qa1's dead-canvas drag, where the press's commit destroys
  the canvas and the TclError from the corpse is the point.)
- **A mocked method is un-mocked with `del app.<name>`**, which
  un-shadows the real bound method — never by re-assigning a value
  saved earlier, unless that value is the script's own top-of-file
  baseline mock. A saved "original" can itself be an earlier section's
  leaked mock: qa7 once saved-and-restored an always-`'occurrence'`
  scope prompt this way, and the leak silently shadowed the real
  method for the rest of the run.
- **A check that reads a stored list whole sets that list first.** A
  section's starting state is its own to make, not whatever the sections
  before it left. qa6's spelling checks read the list of notes with
  spelling off as exactly one note, and broke the day an earlier
  section's welcome note, brought back from About, began to be made with
  its spelling off (2026-12-18). The list is now cleared at the section's
  start, as it already was at its end, and the checks kept their strength:
  their six mutants still fail them.
- **Whatever the app asks the desktop, a test answers for it.** Two such
  questions exist: who owns the foreground (popups hide when it is not
  the app) and whether the mouse's primary button is down (the window's
  resize freeze lays nothing out while it is — the PHYSICAL button,
  anywhere on the desktop). The second was not pinned when it arrived,
  and the travel story went red while a person was clicking in another
  program: the app started as if its edge were being dragged, its note
  list was still unlaid — one pixel tall, never mapped — the story's
  clicks on a card were dropped, and chapter 3 reported a share code left
  on screen after a switch that never happened. Reproduced by answering
  "held" for the app; one run in two failed exactly so. `_qa_pin(NO)`
  (`pin_the_desktop`) now answers both, for every script and story that
  calls it; the three tools that build the window themselves pin the
  button too. A check ABOUT the freeze answers the button on the
  instance (qa9 does), and the real question stays reachable as
  `_desktop_pointer_button_held`. And a story's click now fails where it
  missed — `_open_note_by_clicking` is true only if that note opened —
  instead of three lines later, blaming the app.
- **A block that swaps `app.notes` under a live editor resets the
  editor first.** A pending autosave saves what the editor holds into
  whatever notebook is in place when it fires: qa4 once grew to 301
  notes in four runs of five because an unsaved note from the block
  before landed in its fixture. `app.new_note()` before the swap, and a
  fixture check that counts the notes.
- **A fixture check states the premise the real check needs.** The
  rename's "keeps its place" check could not fail while the renamed
  category was already the last one — renaming it to the end changed
  nothing. The fixture now adds a category after it, and a check says
  so before the real one runs.
- **A mutant must compile.** Removing the only statement of a block
  leaves an IndentationError, and the run proves nothing — it read
  NO-RUN twice here before the runner learned to compile the mutated
  file first and refuse it at once (`tools/mutate.py` does). Put `pass`
  where the statement was.
- **A photograph can lie about stacking.** The screenshot helpers pin
  the main window topmost for the grab, which changes what is on top of
  what: a question photographed "under" a popup was, by Windows' own
  `WindowFromPoint` (`winfo_containing`), on top at every button.
  Judge stacking by asking Windows, never from a photo.
- **"invalid command name … ("after" script)" on stderr after a
  restart simulation is harness noise.** qa1, qa5 and qa8 destroy an app
  and build another in the same process; Tcl's notifier is per thread,
  so the next app's event loop fires the old one's timers. The app is
  not affected (closing it ends the process). Any OTHER background error
  is real — capture `bgerror` in a check, as qa9 does, because Tk
  reports it to nobody by default.
- **Generated events carry time 0.** Tk pairs two presses into a
  `<Double-Button-1>` by time and place, so any two generated presses at
  one spot are a double-click to Tk. A check about single clicks spaces
  them in place or passes `time=`; a check about double-clicks passes
  both times explicitly. A held key is the same: the app never takes a
  press of time 0 for Enter held down (`_enter_repeats`), so every other
  check's Enter is a press of its own, and a check of a held key passes
  `time=` to each press and release, in both of its shapes (presses alone,
  as Windows repeats; a release and a press at one time, as X11 does),
  and keeps them out of the run's `REAL KEYS` (below), which would take
  them for someone typing.
- **The names gate reads the qa scripts and the unit suites too.** A
  name borrowed from a removed block (a seed's `os`, `io`) fails the
  gate the moment the script is read, instead of halfway through a run.
- **A check reads the broken state it exists to catch without raising.**
  test_data_safety's junk-in-the-Trash check asked every entry `.get()`
  — and under its own mutant the entries were the junk, so the script
  died with a traceback and the mutant read NO-RUN instead of KILLED.
  Read what comes back the way the bug would leave it.
- **Press the key a person presses.** The styled-delete checks generated
  `<<Cut>>`, the menu's way, and passed while Ctrl+X itself — which
  reaches a virtual binding as the key's own press — gave the bold back
  plain. Generate the key with its modifier (`<Control-KeyPress-x>`),
  and its release too when a `<KeyRelease>` binding is part of the
  story. Anything a key would do to the machine's clipboard is kept in
  the process: rename Tcl's `clipboard` and `::tk::GetSelection` for the
  block and put them back in a `finally`, as qa1 does.
- **The machine's clipboard is out of the suite's reach.** It is shared
  with every program on the machine: one holding it open for an instant
  made a paste read nothing, and qa1's copy-and-paste check went red three
  times on a developer machine while Linux stayed green — a wait for one
  good read only moved the race to the paste's own read. `pin_the_desktop`
  gives every app a script builds a stand-in kept in the process
  (`_qa_support.CLIPBOARD`), so no check can race another program, and a
  run no longer writes over the owner's clipboard while she works.
- **A run says when the keyboard was real.** The clipboard, the
  foreground and the mouse button are answered for the suite; the
  keyboard cannot be — a key pressed on the machine while a script's
  window holds the focus reaches the app under test. A qa5 check went red
  once in sixteen runs and never in twenty-five repeats, while the
  break-it agents' probes caught a person's keys arriving in their
  windows. `pin_the_desktop` now notes every key event whose time is not
  0 (generated events carry time 0) and prints `REAL KEYS: N key
  event(s) …` at exit. A red in a run that printed it is reproduced in a
  run that did not before it is believed or dismissed; a red in a run
  that did not print it is never blamed on the keyboard.
- **A rename renames every mention at once.** The pass that put the
  suite into English on 2026-09-29 renamed qa8's control note to
  `OtherNote` line by line, and left the check that it is filtered out
  asking about the note's old Romanian title — a title no note had any
  more, so the check could not fail. Data a check names is renamed
  across the whole file in one replacement whose count is known before
  it runs, and the check is then made to fail once on purpose.
- **"Is every control in sight?" is asked by one helper, and it has two
  blind spots to remember.** A row given less width than it asks loses
  what was placed last, in silence, and under CI's fonts four rows did
  (the colour's swatch, "This day:", "Save as template", Settings'
  dropdowns). `out_of_sight` in `_qa_support.py` asks every button, label
  and tick box under a widget, for qa5 and qa6 alike. The first sweep
  written for it found nothing anywhere, because it walked only what pack
  and grid place: the editor and Settings are canvas windows, and the walk
  stopped at the canvas. It was believed only once it found the one case
  already known. Its second blind spot was a frame squeezed to nothing,
  which takes its button along with it, so nothing in it was drawn to be
  asked. It now names such a frame by the first control it holds.

  And a layout can be decided by the order of Tk's passes. A Settings row
  built with its words packed first gave its button 1 px of 81 under
  Linux, and its full width here, because here the words happened to wrap
  before the row dealt out its width. A check that fails on one machine
  only is completed by one that asks for the rule itself (the control
  packed first), so the mutant dies everywhere. And it is still run
  against the fix taken out on the machine where the breakage was seen:
  there, the real pages failed exactly as the sweep had found them.
- **A scaled screen is simulated, not waited for.** With Sharp text on,
  Windows gives the app fonts half as big again at 150% while its pixel
  sizes stay, unless the app grows them (`px`, `_SIZES_AT_100`,
  `_scale_drawing`; see ARCHITECTURE). No CI machine has such a screen,
  so qa6 builds a second app with Tk's scaling set before anything is
  built, which is exactly what Windows does to a program that declares
  itself aware, and asks `out_of_sight` of it at 150% and 200%. Four
  things learned doing it. The first push went red on CI's Windows
  runner only: its screen is 1024x768, the app held its scaled window to
  that screen as it should, and the sidebar's last buttons had no room —
  a screen Windows never pairs with 150%. A check must not take its
  verdict from the machine it runs on, so the scaled app is built with
  room for its whole window, and holding a window to a small screen is
  asked on its own, with the screen stood in for. It was reproduced first,
  on a 1024x768 virtual display, and passes on both sizes now. A popup
  opened at the same moment as a tab
  switch is closed by that tab's own deferred redraw, so it opens once the
  page has settled. A wait for a popup must ask whether it still exists,
  or the check crashes instead of failing. And the real declaration cannot
  be made inside the suite's process, which already has windows and could
  change its own drawing halfway through. It is made in a process of its
  own that opens none, and Windows is asked what it made of it.
- **The machine's dictionaries are pinned away; spelling is checked with a
  stand-in.** Windows' spell checker is the machine's: an English Windows
  underlines what a Linux runner never does, so `pin_the_desktop` gives
  every app no dictionary at all, and qa6's spelling block gives its app one
  that knows exactly which words are wrong. Two things it taught. A key a
  check generates goes to whichever window has the focus, not the one
  named, so a typing check takes the focus first (`_take_focus`); without
  it the first version watched an empty event list. And that same check
  found a real gap: the comments box's autosave was bound after the
  spelling, without `add="+"`, and replaced it, so comments were never
  looked at as they were typed. The spelling binds on a tag of its own,
  put first among the box's tags, and no binding made later can replace or
  stop it. The clipboard is the machine's too: off Windows the app's writer
  takes no HTML, so the check that a copy carries no red line read nothing
  on Linux and failed there alone. A check on what a copy carries catches
  it on its way to `clipboard.write`, as qa1's `_stub_clipboard` does.
- **Under the mutant it guards, a check fails; it never stops the
  script.** The full catalogue, run whole on 2026-10-13, came back with
  four NO-RUN verdicts, from checks written on 8 and 12 October, that had all
  caught their mutant, and then died before the footer. Three were qa3
  going on with a copy that the mutant had never let be made: sorting its
  missing file (`None`) among the file names, and then, once that was
  mended, deleting it. A whole block that leans on a fixture is read
  through for the fixture's absence, not just the line that broke first.
  One was qa1 releasing the mouse on a checklist row that its own
  press had destroyed: `fire` refused the release, the refusal escaped,
  and the script ended. Each check now fails on what it finds. `fire`
  skips exactly one kind of release: the one aimed at the widget its own
  press destroyed, which in a person's hand lands on nothing too. Every
  other undeliverable event is still refused.

  The same run found the opposite case, a check that could not fail. "While
  a turn-off of the repeat waits, the way in is not offered" ran after a
  step that changed the series' rule. That step put every day back on the
  schedule, so there was no way in left to withhold, and the mutant that
  took the guard out survived. A check that asserts something is *not*
  there re-asserts, right before it, that the thing would otherwise be
  there (`fixture: ...`).
- **Space on one of Tk's own buttons runs its command 100 ms later.**
  Tk answers the key by scheduling `tk::ButtonInvokeEnd` (8.6.15 on
  Windows, 8.6.16 in the Linux image), so a check that generates
  `<space>` and reads the result after one `update()` reads the moment
  before the press. Found when the first fix for "Show N more" looked for
  the keyboard straight after the key and saw the button still standing.
  Settle past it, as qa6's `_kr_press` does. And a widget found by walking
  the whole Settings content may live in a section that is hidden but
  alive (General, Appearance and the other sections built once): a check
  of "the box on this page" found General's name box behind Keyboard
  shortcuts. Look inside the section showing (`settings_<key>_panel`).
