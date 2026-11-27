I'll start Dogspeak the way a returning user would and look at the window before I click anything.The status line already says how long a take can be. I'll open Drafts next and look for "Reply to Sam about Friday".One recording can be **1 minute 55 seconds**. The status line says "Up to 1:55 per take", and while a take is running the timer reads against that same limit (`0:03 / 1:55`).

**1. Rename "Reply to Sam about Friday" — done, 5 runs.** The title box is the name. I selected it, typed "Reply to Sam", and the drafts list showed the new name.

**2. Record from the USB headset — done, 3 runs.** The mic menu lists "Microphone (USB headset)". Record switched to Stop, and the take landed as a new line.

**3. Change the shortcut to Ctrl+Alt+D — not done, 10 runs.** The window shows Ctrl+Alt+R and never offers a way to change it.

**4. Delete "Prompt: summarise the meeting" — done, 2 runs.** Delete asks first, then the draft is gone. The other two drafts stay.

**5. How long one recording can be — done, on the first look.** 1 minute 55 seconds.

## 1. Each job

**Rename.** Runs: `t1-start`, `t1-drafts`, `t1-drafts2`, `t1-open-sam`, `t1-rename`.

I hesitated once. I aimed at Drafts and hit New. I expected the drafts list. I got an empty "Untitled" draft still warming up (`shots/t1-drafts/drafts.png`). New sits immediately left of Drafts, and both labels are readable. The next click opened Drafts. "Reply to Sam about Friday" was the second row. Clicking the row opened it, with the name in the title box. Select-all and typing "Reply to Sam" stuck. The list then showed "Reply to Sam" (`shots/t1-rename/list.png`).

**USB headset, one take.** Runs: `t2-mic`, `t2-record`, `t2-stop`.

The mic control says "System default" and has a microphone icon. The menu is three plain names: System default, Microphone (USB headset), Microphone Array (Realtek Audio) (`shots/t2-mic/menu.png`). I did not have to guess which one was the headset. Record started an "ON AIR" take and the button became Stop (`shots/t2-record/rec1.png`). I waited to see if it stopped on its own. It kept going, so I stopped it. The draft gained: "um so I wanted to, uh, write a quick note to the team about moving the launch to Friday" (`shots/t2-stop/done.png`).

Hesitation: after the menu closed, the control read "Microphone (US" with the S cut off (`shots/t2-record/selected.png`). I could not re-read the full name. I already knew which row I had picked, so I went on.

**Shortcut.** Runs: `t3-menu`, `t3-hover`, `t3-click-hotkey`, `t3-dropdowns`, `t3-chevron`, `t3-right`, `t3-more`, `t3-tips`, `t3-f1`, `t3-rebind`. Still Ctrl+Alt+R at the end (`shots/t3-rebind/rebound.png`).

- I expected the ≡ button to be a menu. It hid the suggestions panel (`shots/t3-menu/menu.png`). Hovering it says "Show or hide suggestions" (`shots/t3-hover/tip-menu.png`).
- I expected clicking "Ctrl+Alt+R" to edit it. A click did nothing. A double-click only highlighted the R. Right-click offered Copy and Select All (`shots/t3-right/dbl.png`, `shots/t3-right/rstatus.png`).
- The small menu by Purpose is cleanup style (Email, Notes, Essay, and so on). "Version 2 of 2" is draft history (`shots/t3-chevron/chevron.png`, `shots/t3-chevron/version.png`).
- While aiming at that small menu I hit Clean up. The banner said it was sending the draft to Claude and that Esc cancels (`shots/t3-dropdowns/purpose.png`). Esc brought it back.
- The editor's right-click menu is Undo, Cut, Copy, Paste, and move line. No settings (`shots/t3-right/reditor.png`).
- F1 did nothing (`shots/t3-f1/f1.png`). Clicking the shortcut and pressing Ctrl+Alt+D left the label unchanged.

This copy has no tray icon, so I could not check a tray menu.

**Delete.** Runs: `t4-delete`, `t4-confirm`.

Drafts, then Delete on "Prompt: summarise the meeting". A warning appeared: "The draft and its saved transcripts are removed. This cannot be undone." with Delete and Cancel (`shots/t4-delete/after.png`). The warning does not repeat the draft's name. The row title was still visible above the warning, so I confirmed. The list then had only the bug report and the reply to Sam (`shots/t4-confirm/gone.png`).

**Length.** On the first screen, beside Ready: "Up to 1:55 per take" (`shots/t1-start/start.png`). During the take the same limit is the right-hand number (`shots/t2-record/rec2.png`). It moved from 0:01 to 0:03 in about two seconds, so this is minutes and seconds. Clicking the words opened nothing further.

## 2. What worked well, and should be kept

The status line answers two everyday questions at once: it is ready, the shortcut is Ctrl+Alt+R, and a take can be up to 1:55.

Drafts are a short list with the name, a snippet, and Delete. The open draft is highlighted. Clicking the row opens it. The title box is the name, and editing it updates the list.

The mic menu uses the device's real name. Record turns into a labeled Stop button, with an ON AIR banner and a timer. The transcript is added as another line in the draft.

Delete explains that transcripts go too and that it cannot be undone, and Cancel is right there.

Tooltips tell you the shortcuts: New draft (Ctrl+N), Open a draft (Ctrl+O), Record (Ctrl+Alt+R), Copy all text and clear this draft (Ctrl+Shift+X), Clean up (Ctrl+Shift+L). Revert says "Go back to the previous version."

## 3. Broken, and I am sure

The closed mic control cuts off the device name. "Microphone (USB headset)" is drawn as "Microphone (US", with the S sliced off by the arrow (`shots/t2-record/selected.png`).

Tooltips land on top of the controls underneath them.

- Hovering New covers the R in "Ctrl+Alt+R" (`shots/t3-more/tipnew.png`).
- Hovering Record draws "Record (Ctrl+Alt+R)" across the Purpose field (`shots/t3-tips/tiprecord.png`).
- Hovering Copy & Clear draws its tooltip across the Clean up button (`shots/t3-tips/tipcopy.png`).

## 4. The one thing I would change

Let me change the recording shortcut from the status line that already shows Ctrl+Alt+R. That is where I looked, and every menu I could open was about something else.