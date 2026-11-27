I'll start Dogspeak the way a returning user would, with a week of use already behind it, and look at the window before I click anything.The window is already open on a draft called “Bug report for the sign-up page.” The status line says a take can run up to 1:55, which answers the length question before I touch anything else. Next I’ll open Drafts and look for “Reply to Sam about Friday.”The draft opened on the first click and the title sits in an editable field at the top. I’ll select that title and change it to “Reply to Sam,” then check the drafts list.The microphone list is open. The second row is the USB headset, so I’ll select that and record one short take.Settings explains the shortcut: click the field and press the new keys. I’ll set it to Ctrl+Alt+D and close so it saves.The microphone button now reads “Microphone (USB headset).” I’ll record one take on it.The status line now says Ctrl+Alt+D, but the keystroke typed a “d” into the draft instead of recording. I’ll check whether the new shortcut actually starts a take, and whether the old one still does.All five jobs are done. The recording shortcut is the one that does not do what it says.

## 1. Did it work?

**1. Rename “Reply to Sam about Friday” to “Reply to Sam” — done, 3 runs.**
I opened Drafts (`shots/drafts/drafts.png`), clicked the row, and the draft opened with that name in the title box (`shots/open-sam/opened.png`). The box looks like a text field, so I selected it all and typed the shorter name. It stuck, and the list showed “Reply to Sam” (`shots/rename-sam/typing.png`, `shots/rename-sam/list.png`). No retry.

**2. Record from the USB headset — done, 5 runs.**
The microphone control at the top opened a list (`shots/mic/mic.png`). My first click landed on the lower row. The button then read “Microphone Array (Realtek A…”, which is the wrong device (`shots/record/device.png`). I had aimed at the headset and hit the other one. Arrow keys did not get me onto the headset either (`shots/mic-keys/chosen.png`). The next click, on the upper row, set “Microphone (USB headset)” (`shots/usb/device.png`). Record then turned into an orange Stop, the bar said ON AIR, and the take came back as “USB headset check.” (`shots/usb-take/recording.png`, `shots/usb-take/after.png`).

**3. Change the shortcut to Ctrl+Alt+D — the label changed, the keys do not record. 3 runs to set it, 3 more to check.**
The menu has Settings (`shots/menu/menu.png`). Under Recording shortcut the line says to click the field and press the new keys (`shots/settings/settings.png`). I did that. The field and the status line both changed to Ctrl+Alt+D (`shots/shortcut/field.png`, `shots/shortcut/closed.png`). Pressing Ctrl+Alt+D after that did not start a take. It typed a “d” onto the end of the draft: “not on wifi.d” (`shots/hotkey/recording.png`, `shots/awaykey/away.png`). The same thing happened with Dogspeak in front and with another app in front. The Record button still works. The tool’s Ctrl+Alt+R shortcut still starts a recording after the change (`shots/oldhot/after-r.png`).

**4. Delete “Prompt: summarise the meeting” — done, 2 runs.**
Each row has Delete. The warning names the draft and says this cannot be undone, with Cancel marked as the safe button (`shots/delete-ask/ask.png`). I clicked Delete. The list then had only the bug report and the Sam reply (`shots/deleted/list.png`).

**5. How long one recording can be — done, on the first look.**
The status line says “Up to 1:55 per take” (`shots/start/start.png`). While a take is running the timer reads `0:01 / 1:55` (`shots/usb-take/recording.png`). One take can be 1 minute 55 seconds.

## 2. What worked well

The status line tells you the state, the shortcut, and the time limit without opening anything. Recording is obvious: the button becomes Stop, the bar says ON AIR, and it says Enter stops and Esc cancels. Drafts are a short list with the name, a preview, and Delete. The title is editable and the list updates straight away. Delete asks first, names the draft, and leaves Cancel as the focused button. The shortcut setting is one sentence: click the field and press the keys. The headset’s full name fits in the microphone button.

## 3. Broken

The recording shortcut does not record. After it is set to Ctrl+Alt+D, and the status line says Ready · Ctrl+Alt+D, pressing those keys types the letter d into the draft. Screenshots: `shots/awaykey/away.png` and `shots/hotkey/recording.png`.

I am not treating the empty line 4 in `shots/usb-take/after.png` as a fault. The new sentence landed on line 5, with a blank line above it. The draft already had a blank line 2, so that may be a gap between takes.

## 4. The one thing I would change

Make the shortcut you just saved the keys that start and stop a recording. The screen already says Ctrl+Alt+D. Those keys should record, and they should not type into the draft.