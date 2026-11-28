# How I test

My testing lives in a spreadsheet, the test plan: {{test_cases}} test cases, counted on
{{plan_date}}. I test the installed app against it before every release. A case I pass is one I have seen pass, and a pass that came
from the scripts says so.

## The plan in numbers

- **{{test_cases}} test cases.** Each has its steps and the result it expects, and once run, what
  actually happened, the build, the date and who tested it.
- **{{hand_passed}} passed by me, by hand**, among them every case that needs a person's eye.
  The other {{script_passed}} were passed by automated scripts, and are marked as theirs.
- **A failure is a bug report, a fix and a retest.** Case 19, for example, failed on 0.84.341: it
  became [BR-2](#br-2-the-app-stops-responding-after-pasting-50000-words) below, one of the bugs
  from that pass reported together in GitHub issue [#245]({{repo_url}}/issues/245); it was fixed
  in 0.84.357, and passed on the retest. The plan keeps the pass on the build that fixed it.

## How the plan is used

- **Every case says what automation already covers**, and what is left to my hand.
- **What only a person can judge is marked**: whether a screen reads well, whether the safe
  button is the one the eye lands on.
- **Anything left to check after a change becomes a case**, not a note in a conversation.

## Two test cases

Every case uses the same template: area, priority, preconditions, steps, expected result, status,
and what automation covers.

### Case 9 - Cancel a delete

- **Area / Sub-feature:** Notes · Delete
- **Priority:** High
- **Status:** Pass

**Preconditions:** At least one note exists.

**Test Steps:**

1. Open a note.
2. Click 'Delete'.
3. Click 'No' on the confirmation.

**Expected Result:** The note is NOT deleted and remains in the list.

**Automation:** In part. A script answers No and checks that the note is still in the list and not
in the Trash; when the fix was broken on purpose (a mutant), this check caught it. Left to my
hand: the question, answered by a person.

### Case 43 - 'Group by category' checkbox in Light mode

- **Area / Sub-feature:** Themes · Checkbox styling
- **Priority:** High
- **Status:** Pass

**Preconditions:** The app is open.

**Test Steps:**

1. Switch to Light mode.
2. Look at the 'Group by category' checkbox in the sidebar.

**Expected Result:** The checkbox background is white with a black check mark, not
black-on-black.

**Automation:** Automated now: on every theme, a script measures this box's check mark against its
background. It began as a manual case. Nothing crashed and nothing failed; the checkbox was simply
invisible, a bug no script noticed until one was written for it.

## Bug reports

My manual testing found many bugs along the way. My notes from my first full pass, more than 500
cases on the installed app, also led to four new features. A bug report here says where the bug
was found, the steps to see it, what should happen and what did, how bad it is, and how soon it
should be fixed.

**Severity** is how badly a bug hurts the person using the app; **priority** is how soon it should
be fixed. They are not the same: BR-2 hurts a lot, but only with a very large text. Two reports
are written out in full here: BR-2, from my first full pass on the desktop, and BR-P1, from the
phone (the P is for phone).

### BR-2: The app stops responding after pasting 50,000+ words

| Field | Detail |
|---|---|
| **Build** | 0.84.341 (the packaged `.exe`), Windows 11 |
| **Test plan** | Case 19; GitHub issue [#245]({{repo_url}}/issues/245), with other bugs from the same pass |
| **Precondition** | A text of 50,000+ words is copied; a note is open. |
| **Steps** | 1. Paste the text into the note. |
| **Expected** | The text is pasted, and the note saves without freezing. |
| **Actual** | The app froze ("Not responding") and had to be closed by force. After reopening it, the clipboard no longer held the text, and only 1,351 words had been pasted. |
| **Severity** | Major: the app hangs and the text is lost. |
| **Priority** | Medium: it needs a very large text. |
| **Frequency** | Seen once; reported, then retested after the fix. |
| **Fixed in** | 0.84.357: copying a long note no longer freezes the app. A single paragraph that long is still slow, a known limitation; I decided against a warning. |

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

### More, one line each

Six more of the bugs I found, each of them fixed:

- On the dark themes, the ticks in Share notes and Settings → Duplicates did not show, though they
  were taken.
- Changing the theme said "Note updated", though no note had changed.
- Importing a backup with notes I already had offered no "import anyway".
- Table cells copied into Word lost every colour.
- In a narrow window, a long checklist item's delete button was squeezed out, so the item could
  not be removed.
- On the phone, a note with a table showed lines of bars as its preview in the list.

The bugs, the steps and what I saw are mine; the agent
helped me put them into this format. How I test, and one bug followed from the screen to its
cause, are in [In my words](IN_MY_WORDS.md#how-i-test). The full plan excerpt and every report are
on GitHub: [How it's tested](TEST_PLAN_EXCERPT.md) and [Bug reports](BUG_REPORTS.md).
