# How it's built

I build software with Claude Code, an AI coding agent. It writes most of the code. I decide what
gets built, I write the rules it has to follow, and I check its work until I trust it. This page
shows how that works on Note Organizer.

## Who does what

I decide what the app does. The agent suggests options and tells me how much work each one would
take, and I choose. Sometimes my answer is no. I turned down a cloud sync, and I turned down
importing Markdown files as notes.

The agent writes the code, and drafts the pull requests (the change it asks me to accept) and the
bug issues. I read them, open them on GitHub and merge them myself. Nothing reaches the app
without my approval.

I test the installed app against my [test plan](testing.html). A script can tell me that a button
works. Whether a screen is clear, or whether the safe button is the one you notice first, is for
me to judge.

## The rules I gave the agent

The agent works from a rules file, [CLAUDE.md](../CLAUDE.md), that grew with the project. Most of
its rules are there because something went wrong once. A few of them:

- For anything bigger than a small fix, explain the plan first and wait for my yes.
- Fix the cause of a problem, not each case of it. A check that fails, then passes when it runs
  again, is not fixed.
- Never run tests where they could touch real notes.
- Every fix comes with a check, and the check has to fail when the fix is taken out.
- Say what you did not check.
- Ask before anything goes to GitHub, so I can test the app first.

The rule about real notes is there because a test once rewrote mine; that story is below. And I
don't rely on the agent remembering the important rules. The tool itself refuses the commands
that could delete my notes, and automatic checks reject a change that breaks a rule, like a
colour too faint to read.

## One change, start to finish

1. **A plan.** The agent explains what it will change and what that could break. I approve it or
   send it back.
2. **A separate copy of the code** (a branch), so nothing touches the app until I merge it.
3. **The fix and its check.** Then the fix is removed on purpose, to watch the check fail. A check
   that passes either way proves nothing. This is called mutation testing, and the project keeps
   {{mutants_text}} of these deliberate breaks, ready to run again.
4. **Then the real app.** Scripts click through it the way a person would. They close it, open it
   again and photograph its window; on Android, a script does the same on an emulator. The agent
   looks at every photo, and anything that needs a human eye goes into my test plan.
5. Then it's my turn: I read what changed and how it was tested, merge it, build the app and test
   it by hand.

You can see a real one in [pull request #331]({{repo_url}}/pull/331). It fixed three bugs I found
while testing the app, and it says what was wrong, which checks prove the fixes and which test
cases I walked by hand.

## What I caught

The agent is fast and very sure of itself, and sometimes wrong. Here are some of the mistakes I,
or my checks, caught, and what changed afterwards.

- **It ran tests in the wrong folder.** One of them rewrote my real notebook, and the notes came
  back only from the app's own backup, minus that day's work. Since then, tests run only in a
  throwaway copy, and refuse to start next to real notes.
- **Some checks checked nothing.** Several of the checks written for one fix still passed when the
  fix was removed. Removing the fix on purpose showed it, and since then each check has to name
  exactly what it expects.
- Once, **it described a screen it had never opened**, working only from the code. Now a problem
  counts only after someone has seen it in the app.
- I noticed in my re-checks that **it had marked test cases as passed** when its scripts covered
  only part of them. I set those cases back to Not Tested and tested them myself.
- In the final audit, **it suggested reading the test plan in samples** and stopping there. I
  asked for the whole plan, case by case, and that pass found problems the samples had missed.

## How I thought about the design

- The first start opens a welcome note that shows each part of the app.
- There are eight themes, four light and four dark, and a check stops any colour too faint to
  read.
- I don't rely on colour alone: Save is the only filled button, and the tab you are on stands
  taller.
- Before something you cannot take back, both Enter and Escape choose the safe answer, and a
  deleted note waits in the Trash.
- The arrows that reorder a checklist sit next to the boxes, away from the bin, so a slip of the
  mouse moves an item instead of deleting it.
- Settings used to have its sections on one side and their buttons in the middle, and my eyes
  zig-zagged across the page. I made a mock-up in HTML of how it should look, and we built it: the
  sections in a list on the left, one open on the right.
- On the phone, the checklist, comments and calculator are added from a menu, so a note that does
  not need them stays light.

## What it is made of

The Windows app is written in Python with Tkinter, and the Android app in Kotlin with Jetpack
Compose. Both keep notes in the same plain files. The code is public:
[the repository on GitHub]({{repo_url}}).

## What comes next

AI reviewers helped me find problems, but they aren't real users. Nobody who is colour-blind has
tried the app yet, and I only checked the colours with simulations. Now that both apps are out, I
follow the reviews they get in the Microsoft Store and on Google Play, and what people point out
there guides what I change next.

My own account of the project is [My story](my-story.html). The full rules, and how the final
audit went, are in [How Note Organizer is built with an AI agent](AI_WORKFLOW.md) on GitHub.
