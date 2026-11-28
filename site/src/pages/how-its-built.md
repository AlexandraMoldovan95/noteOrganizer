# How it's built

I built Note Organizer with Claude Code, Anthropic's AI coding agent. I decide what the app does,
test it by hand and approve every change; the agent writes most of the code. This page is the
short version: what the app is made of, who does what, how one change travels, how the agent's
work is checked, where the agent was wrong, and how I thought about the design.

## What the app is made of

The Windows app is written in Python 3.13 with Tkinter, the interface toolkit that comes with
Python, and one other library, Pillow, to show pictures. Its menus, popups and questions are drawn
by the app itself rather than by the system, so they look the same in all eight themes.

The code is in two layers. A core holds the rules (what a note is, how a note repeats, tables,
share codes, backups) and never touches the interface; the interface is built on top of it. The
core is tested on its own, without a window. In the repository the core is 18 modules and the
interface 7 parts, around one entry file that is still large: the window's shared part, split as
far as measuring its calls supported. The notes are plain JSON files in a folder of the user's
profile: no database, no account, no server. Export and import run in the background, so the
window stays usable while they work.

The tests are Python scripts too: unit suites for the rules, and suites that drive the real
window, about {{checks}} checks in all, run on Windows and on Linux for every change. The code is
public: [the repository on GitHub]({{repo_url}}).

The Android app re-creates the desktop's rules in Kotlin, and checks that read the desktop's own
code make sure the two apps agree on what a note is.

| | Windows app | Android app | This site |
|---|---|---|---|
| Language | Python 3.13 | Kotlin | HTML, CSS and JavaScript |
| Interface | Tkinter, every menu drawn by the app | Jetpack Compose | Written by hand, no framework |
| Notes kept as | Plain JSON files, no database | The same files, in the same format | In the visitor's browser (the demos) |
| Published as | An MSIX package, in the Microsoft Store | An app bundle, for Google Play | Static pages |

## Who does what

| | Me | The agent | Tools |
|---|---|---|---|
| What the app does | I decide, and turn ideas down, such as a cloud sync or importing Markdown files as notes | Proposes options, with their trade-offs | - |
| The code | I approve every change before it is published | Writes it, under written rules ([CLAUDE.md](../CLAUDE.md)) | Automated checks on every change, on Windows and Linux |
| Is it right? | I test the installed app against my [test plan](testing.html), and judge what no script can see | Proves each fix with a check that fails without it, and photographs the real app | About {{checks}} automated checks |
| GitHub | I open and merge every pull request | Writes their texts, for me to review | - |

## One change, start to finish

1. **A plan first.** The agent explains what it will change and what that could break. I
   approve it or send it back.
2. **A branch of its own.** Nothing reaches the app until I merge it.
3. **The fix, with its check.** The fix comes with a check, and then the fix is broken on purpose,
   to watch the check fail. A check that still passes without its fix proves nothing. This is
   mutation testing: each mutant is a small edit to the code that undoes a fix, kept in a catalogue
   and run by the project's own tool. There are {{mutants}} of them, ready to run again.
4. **The real app.** Scripts use the app the way a person would, pressing keys, closing it and
   opening it again, and photograph its window. The agent looks at every photograph; the screens
   that need a person's eye are marked in the test plan for me.
5. **Every check, on two systems.** All the automated checks run on Windows and on Linux.
6. **My turn.** I read what changed and what was tested, approve it, merge it, then build the
   app and test it by hand.

One real example: [pull request #331]({{repo_url}}/pull/331) fixed three bugs from my own field
test. It says what was fixed and why, which mutants prove the new checks, which test cases I
walked by hand, and it closes the issue that reported the bugs.

## How the agent's work is checked

The rules that matter most do not depend on the agent remembering them:

| Rule | How it is held |
|---|---|
| Tests never run where they could delete real notes | Enforced: the agent's permission settings refuse a destructive script in the project's folder, and the test runner works only in a throwaway copy |
| Text stays readable in every theme | Enforced: a contrast check stops a change with a colour too faint to read |
| Every change to the app's code names the deliberate break that guards it, or says why it has none | Enforced on every change |
| Publishing and merging | Held by me: nothing is published without my yes |
| Looking at the photographs, and saying what was not checked | Asked, and checked in my review |

Two more habits hold it together. A problem an AI reviewer reports is checked in the code, or in
the app, before anyone believes it. And every report ends with what it did not cover, so a gap is
named rather than hidden.

Before the stores, both apps went through one long audit: AI reviewers tried to break them from
different points of view, each serious finding was checked before it counted, every fix came
with its check, and I walked the test plan on the final builds.

## Where the agent was wrong

The agent writes most of the code, so its own mistakes are the ones to know. Five of them:

| What happened | How it came to light | What changed |
|---|---|---|
| It ran tests from the wrong folder, and one rewrote my real notebook | The app opened on an empty notebook; it came back from its own backup, less that day's work | Every test runs only in a copy outside the project, and refuses to run beside real notes |
| A test sized its data from a number a deliberate break had made huge: 43 GB, and Windows' desktop crashed | I saw the graphics error; Windows' memory log named the process | Every test run has a memory limit and waits its turn |
| Four of ten checks for one fix still passed with the fix broken | The deliberate breaks | A check names exactly what it expects |
| It described a Delete question it had never opened, from reading the code | Each claim checked in the real app | A finding counts only once it is seen in the app |
| It marked test cases Pass from runs that covered only part of them | A later review, reading each case against its test | Each case says what the scripts cover, and what is left to my hand |

## How I thought about the design

I wanted a simple app that anyone can use without a manual, with a clean look on any screen. Some
of the choices:

- **A welcome note** on the first start shows each part of the app.
- **Eight themes, four light and four dark**, with every word readable in each: a check stops any
  colour too faint to read.
- **Meaning carried by shape as well as colour**: Save is the one filled button, the open tab
  stands taller.
- **The safe answer first**: a question about something you cannot take back gives the safe
  answer to both Enter and Escape, and a deleted note waits in the Trash.
- **Room for a slip**: the arrows that reorder a checklist sit beside the boxes, away from the
  bin, so a slip of the mouse moves an item instead of deleting it.
- **Settings, redesigned**: it once had its sections on one side and their buttons in the middle,
  and my eyes zig-zagged across it. I described how it should look, made a mock-up in HTML, and we
  built it: the sections grouped on the left, one open on the right.
- **On the phone, only what a note needs**: the checklist, comments and calculator are added from
  a menu, so a note without them stays light.

I test every change on a light and a dark theme side by side, as much as I can: colours and
functions can break separately.

## What this does not prove

AI reviewers are not users and not experts: they find what a role would look at. The check for
colour-blind eyes was simulated on photographs, and no colour-blind person has used the app yet.
That, and feedback from people using the app, is what comes next.

My own account of the work is [In my words](IN_MY_WORDS.md). Every rule, the audit's numbers and
what it all cost are in the full document on GitHub:
[How Note Organizer is built with an AI agent](AI_WORKFLOW.md).
