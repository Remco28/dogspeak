## Report

I couldn't recover the cleared note after the Undo bar timed out, and I didn't test the Undo button itself. The other four jobs worked, with some hesitation. I did 4 runs in total, and each run repeats the earlier steps, so the counts below are per job, not additive. A few screenshots are in runs a and b; I only name the ones that matter.

**1. Did it work?**

- **Job 1, dictate two takes: done, 1 run.**
  - I waited for "STANDBY · Ready" (`first/start.png`), pressed Record, then Stop (`a/rec.png`).
  - Take 2 went into the draft after a blank line (`a/take2.png`).
  - I guessed that Stop was the same button as Record. It turned into "Stop" and an "ON AIR" banner appeared, so that was clear.
  - I also saw "Enter stops · Esc cancels" but never needed it.
  - I'd normally expect take 2 to continue the same line, so the added blank line was slightly surprising.
- **Job 2, title: done, but it took 2 runs.**
  - I clicked the title field, which says "Untitled", and typed. The result was "UntitledThursday meeting" (`b/entered.png`).
  - The word "Untitled" looks like a placeholder but is real text, and clicking it doesn't select it. I had to press Ctrl+A first (run c).
  - Pressing Enter in the title field did nothing visible.
- **Job 3, copy the note and leave an empty draft: done.**
  - In run a my click on Copy & Clear hit a toast ("Saved · Copied") that covers the Clean up, Copy & Clear and Copy buttons for several seconds (`a/take1.png`, `a/take2.png`). The click did nothing and I had to retry (run b).
  - In run b, Copy & Clear copied both takes, `'Meeting moved to Thursday at three.\n\nPlease bring the budget report.'`, and left an empty draft with a green "Copied and cleared · Undo" bar (`b/cc.png`).
  - The empty draft kept the old title ("UntitledThursday meeting"). I'd expect a fresh note to read "Untitled".
- **Job 4, dictate while in another app: done, 1 run.**
  - After `away`, I pressed the hotkey twice. The clipboard held `'Reminder: send the invoice today.'` with no extra clicks (`c/pillafter.png`). That's good.
  - The text also landed in the draft, which is a bonus but could be unexpected.
  - The "Saved · Copied · paste with Ctrl+V" toast clearly said what to do.
- **Job 5, get the cleared note back: not done, 2 runs.**
  - The Undo bar disappears after about 4 seconds (`b/cc2.png`). Once it was gone I looked in Drafts, which showed only an empty "Thursday meeting" draft (`c/drafts.png`).
  - I also checked the ☰ menu (`d/menu.png`). It has Open a draft and Clear but nothing like history or restore.
  - Someone who notices late has no way back.
  - I never clicked Undo itself, so I can't confirm it restores the text.

**2. What worked well, keep it**
- The status banner, the Record/Stop button change and the global hotkey.
- The toast saying "Copied · paste with Ctrl+V".
- Copy & Clear joining the takes into one block.
- The ☰ menu listing shortcuts.

**3. Broken, sure of it**
- The toast hides the Clean up, Copy & Clear and Copy buttons while it shows, so a click on them is swallowed (`a/take1.png`, `a/take2.png`).
- After Copy & Clear, the empty draft keeps the previous title (`b/cc2.png`). I'm less sure this one is a fault.
- Nothing was cut off or overlapping in the main window. The Drafts popup in `a/drafts.png` is clipped on the right and the Delete button is cut off, though in `c/drafts.png` it looks fine.

**4. The one thing I'd change**
Keep cleared text recoverable: make Undo last much longer, or keep cleared notes in Drafts, so a note I cleared by mistake isn't lost after a few seconds.
