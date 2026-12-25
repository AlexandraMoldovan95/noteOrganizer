# How I test

I keep a test plan for each app, a spreadsheet I go through on the installed app before every
release. The Windows one holds {{plan_summary}}, and the Android one {{android_plan_cases}}. I only
mark a case as passed once I have seen it pass, and the ones passed by scripts are marked as
theirs. On Android, a script also runs the real app on an emulator after every change, tapping
where a person would.

## How I decide what to test

I go through the whole interface and imagine what a person would do: the buttons they would
press, and the combinations worth trying. I test on a dark and a light theme side by side, as much
as I can, because colours and functions can break separately. A tick drawn in the same colour as
its box works perfectly and still cannot be seen.

After a fix, I retest every place in the app the change could reach, not only the one that broke,
and then do a short smoke test of the main buttons. And when I find no more bugs, I don't take it
to mean there are none: maybe I just haven't thought of the scenario that finds them yet. I am
preparing for the ISTQB Foundation certification.

## How I use the plan

- Each case has its steps and the result I expect. When I run it, I write down what happened,
  which build I used, the date and who tested it.
- Each case says what scripts already check and what I still do by hand. I also mark what only a
  person can judge, such as whether a screen is clear.
- A failure turns into a bug report, a fix and a retest. Case 19 failed in my first full pass, and
  it became bug report [BR-2](#br-2-the-app-stops-responding-after-pasting-50000-words) below. I
  reported it in GitHub issue [#245]({{repo_url}}/issues/245), together with the other bugs from
  that pass, and after the fix it passed when I tested it again.

## Testing with real people

Before a new developer's app can go public on Google Play, Google asks for a closed test: a group
of testers with the app on their phones for two weeks in a row. I gathered mine from my family,
from friends who work in offices and from older people who still work, so the app met people of
different ages and with different ease around phones.

I explained what the test was about, then sent the steps and the links to join it and install the
app from Google Play. Through the two weeks I followed up with them and answered their questions.
At the end I asked them a few things in a short questionnaire: what they tried and what they used
the app for, how often, how easy it felt, what they liked and what confused them or was missing,
whether it ever froze or closed by itself, and whether they would recommend it.

Most of them found it very easy to use, many opened it almost every day, and nobody had it freeze
or close. They used it mostly for personal notes, lists and things to remember. They asked for a
short tutorial, icons in Settings and an easier way to find a note's options, and a few small bugs
turned up in merged table cells.

Google asks for all of this in a form before an app can go out: how the testers were found, how
much they used the app and what they said. I wrote mine from their answers, Google approved the
app, and what they asked for went into the updates that followed: a short guide, icons in
Settings, one menu for a note's options, and merged table cells that work as one.

## Two test cases

Every case follows the same template: area, priority, preconditions, steps, expected result,
status, and what the scripts cover.

### Case 9: Cancel a delete

- **Area / Sub-feature:** Notes · Delete
- **Priority:** High
- **Status:** Pass

**Preconditions:** At least one note exists.

**Test Steps:**

1. Open a note.
2. Click 'Delete'.
3. Click 'No' on the confirmation.

**Expected Result:** The note is NOT deleted and remains in the list.

**Automation:** In part. A script answers No and checks that the note is still in the list and
not in the Trash. When the fix was removed on purpose, this check caught it. Left to me: the
question itself, answered by a person.

### Case 43: 'Group by category' checkbox in Light mode

- **Area / Sub-feature:** Themes · Checkbox styling
- **Priority:** High
- **Status:** Pass

**Preconditions:** The app is open.

**Test Steps:**

1. Switch to Light mode.
2. Look at the 'Group by category' checkbox in the sidebar.

**Expected Result:** The checkbox background is white with a black check mark, not
black-on-black.

**Automation:** Now a script measures this box's check mark against its background, on every
theme. It began as a manual case: nothing crashed and nothing failed, the checkbox was simply
invisible, and no script noticed until one was written for it.

## Bug reports

Manual testing found many bugs along the way, and my notes from the first full pass also led to
four new features. Two of my bug reports are below in full. Each one says where the bug was found,
the steps to see it, what should happen and what did, how bad it is, and how soon it should be
fixed.

Severity and priority are different. Severity is how much a bug hurts the person using the app.
Priority is how soon it has to be fixed. BR-2 hurts a lot, but it only happens with a huge text,
so it was not the most urgent.

### BR-2: The app stops responding after pasting 50,000+ words

| Field | Detail |
|---|---|
| **Build** | 0.84.341 (the packaged `.exe`), Windows 11 |
| **Test plan** | Case 19; GitHub issue [#245]({{repo_url}}/issues/245), with other bugs from the same pass |
| **Precondition** | A text of 50,000+ words is copied; a note is open. |
| **Steps** | 1. Paste the text into the note. |
| **Expected** | The text is pasted, and the note saves without freezing. |
| **Actual** | The app froze ("Not responding") and had to be closed by force. After reopening it, the clipboard no longer held the text, and only part of it had been pasted. |
| **Severity** | Major: the app hangs and the text is lost. |
| **Priority** | Medium: it needs a very large text. |
| **Frequency** | Seen once; reported, then retested after the fix. |
| **Fixed in** | 0.84.357: copying a long note no longer freezes the app. A single paragraph that long is still slow, and I decided not to add a warning. |

### BR-P1: On the phone, text typed at the end of a long note is hidden under the keyboard

I was testing the Android app on my own phone with long texts, adding to the end of one, and I
could not see what I was writing: the new words appeared under the keyboard. To see them I had to
put the keyboard down, and then I could no longer type.

| Field | Detail |
|---|---|
| **Build** | The build on my phone on 23 October 2026. Samsung S24 Ultra, Android 16, Samsung's keyboard. |
| **Precondition** | A note whose text is longer than one screen. |
| **Steps** | 1. Open that note. 2. Scroll to the end of the text. 3. Tap after the last word. 4. Press Enter and type a few words. |
| **Expected** | What I am typing stays in sight, above the keyboard. |
| **Actual** | The new words appear under the keyboard, and the screen does not scroll up. |
| **Severity** | Major: nothing is lost, but I cannot see what I write. |
| **Priority** | High: adding to the end of a note is an everyday action. |
| **Frequency** | Every time, on any note long enough. |
| **Fixed in** | 0.11.0 on the phone: the note now follows the cursor. The comments, a table's cell and a template's text had the same fault, and were fixed with it. |

### A few more I found

All of these are fixed now.

- On the dark themes, the ticks in Share notes and Settings → Duplicates did not show, though the
  boxes were ticked.
- Changing the theme said "Note updated", though no note had changed.
- Importing a backup with notes I already had offered no "import anyway".
- Table cells copied into Word lost every colour.
- In a narrow window, the delete button of a long checklist item was squeezed out, so the item
  could not be removed.
- On the phone, a note with a table showed lines of bars as its preview in the list.

I found these bugs and wrote down what I saw. The agent helped me put the reports into this
format. How I tracked the invisible ticks from the screen to their cause is in
[My story](my-story.html#how-i-test). The full plan excerpt and every report are on GitHub:
[How it's tested](TEST_PLAN_EXCERPT.md) and [Bug reports](BUG_REPORTS.md).
