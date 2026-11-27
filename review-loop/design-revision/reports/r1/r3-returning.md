I'll start Dogspeak the way a returning user would, with a week of use already behind it, and look at the window before I click anything.The window is open on the sign-up bug report, with Drafts, a mic menu, and a standby shortcut. I'll locate the Drafts control and open the older Sam draft.Drafts lists three notes, including “Reply to Sam about Friday.” The preview lines are sliced mid-word and the list has a horizontal scrollbar. I’ll open that draft next.The click on the headset row failed inside the tool. I'll look at those screenshots before I try again.The mic button now reads “Microphone (US”, so the headset name is cut off. I’ll confirm that choice, then record a take.## 1. Did it work?

**1. Rename “Reply to Sam about Friday” to “Reply to Sam” — done, 3 runs.** Drafts listed it under the current bug report. I opened it, and the white box at the top changed to that title, so I selected the text there and typed the new name. The list then showed “Reply to Sam”. Screenshot: `shots/sam-rename/list.png`. I paused only because that box is not labelled “name”; it already showed the draft title, and the first edit stuck.

**2. Record from the USB headset — done, 5 runs.** The mic menu lists “Microphone (USB headset)” in plain words (`shots/mic/mic.png`).
- I clicked that row and expected it to stick. The menu stayed open on System default (`shots/record/selected.png`).
- Down and Enter while the menu was open did nothing (`shots/mic-keys/down.png`).
- Escape, then Down, changed the button to “Microphone (US” (`shots/mic-esc/down1.png`). I did not trust that, because the name is cut off and the tooltip says only “Microphone” (`shots/mic-take/tip.png`).
- Opening the menu again showed “Microphone (USB headset)” highlighted (`shots/mic-take/menu.png`). Record, then Enter, added line 5, “Testing the USB headset”, and a “Saved · Added to the draft” pill (`shots/mic-take/done.png`).

**3. Change the shortcut to Ctrl+Alt+D — not done, 7 runs.** The menu’s Settings… opens a dialog whose Recording shortcut reads Ctrl+Alt+R, with a clear button and Default (`shots/settings/settings.png`). Clicking the field and pressing Ctrl+Alt+D left Ctrl+Alt+R in place (`shots/shortcut/set.png`). Clearing it shows “Press shortcut” (`shots/shortcut2`). Ctrl+D, Alt+D, Ctrl+Alt+D, Ctrl+Shift+D, and F8 all left that placeholder. Typing in the Model field in the same dialog also left “claude-sonnet-5-5” unchanged (`shots/shortcut5/model.png`). Typing in the main window’s title box had worked, so this copy never delivered those keys into Settings. I cannot say whether a real keypress on Windows would stick.

**4. Delete “Prompt: summarise the meeting” — not done, 8 runs.** The main menu, hover, and right-click have no Delete (`shots/delete1/menu.png`). The drafts list has a horizontal scrollbar. One click on the right arrow jumps to a column of Delete buttons and hides the titles (`shots/delete2/scrolled.png`, `shots/delete3/once.png`). The third row still ends “…otes in five bullet points for the team.”, which is that prompt. The Delete key and Tab then Enter left all three rows (`shots/delete5/enter.png`). Clicking Delete stalled the session twice, before any later screenshot, so I never saw a confirmation and I cannot say the draft was removed.

**5. How long one recording can be — 1 minute 55 seconds.** The standby bar says “1:55 / take” (`shots/start/start.png`). While recording, the left number counts up against that: “0:02 / 1:55”, with “Enter stops · Esc cancels” (`shots/record/after.png`). Settings has no separate length control. Hovering the label showed no tooltip (`shots/limit/tip.png`). I did not let a take run all the way to the limit.

## 2. What worked well

Keep the status line. Standby says Ready and the shortcut. Recording turns into a red ON AIR bar, a Stop button, a timer, and the Enter/Esc sentence. The numbered lines and the “Saved · Added to the draft” pill make a finished take obvious. Draft titles are readable, and the top box updates when you switch. The open mic menu names System default, the USB headset, and the Realtek array. Settings is grouped into Clean up model, Recording shortcut, and Purpose list, each with a short sentence.

## 3. Broken, and I am sure

The drafts list is wider than its box. Previews are sliced mid-word (“…by Thurs”, “…on r”) and Delete sits off to the right. After you scroll, the titles are gone, so each Delete is only tied to the tail of a sentence. `shots/drafts/drafts.png` and `shots/delete2/scrolled.png`.

The closed mic control shows “Microphone (US”. Its tooltip says “Microphone”, so it does not restore “USB headset”. The open menu does show the full name and the highlight. `shots/mic-take/tip.png`.

The dark recording pill covering Copy is the overlap this copy already warned about. I am not counting that.

## 4. The one change

Put the draft name and Delete on the same row, and let the preview wrap or end in an ellipsis. I had to guess that Delete existed, and once I found it I could no longer read which draft it belonged to.