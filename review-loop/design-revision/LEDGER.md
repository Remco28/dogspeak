# Review-loop ledger: Dogspeak's Windows window, design and finding your way
*Kept by the review-loop skill. Safe to delete this folder once the work is done.*

Success question: Can someone who has never seen Dogspeak do the everyday jobs by looking at the window, without guessing or retrying, and does it look finished enough to trust?
Everyday jobs: dictate into a draft; clean it up for a purpose; compare versions or go back; copy it out and start fresh; find an older draft; switch microphone; change the shortcut.
Rules confirmed with: Frank, 2026-11-27 ("Yes, as written" to the stakes, success question and jobs).
Reviewing: a whole thing (the Qt window as of the design revision), so findings get *untraced* or *from a fix in round n*. Old bugs filed in: BUGS.md.
Profile: web-app-tasks, adapted to a desktop window driven by `drive.py` (stand-ins for speech, microphone and the Clean up model).

Stakes (agreed with Frank 2026-11-27):
- What: the Windows window's design and how easy it is to find your way. Not the code.
- Who relies on it: Frank, every day on Windows; anyone who installs the release.
- How it is really used: dictating into the draft or into other apps (Ctrl+Alt+R); Clean up with his Claude key; Copy & Clear; switching drafts; sometimes snapped narrow.
- What a failure costs: hesitation, a wrong click, a feature not found. No risk to text.
- Stop: two rounds in a row where readers finish every job with no hesitation a change could remove; only taste left. Check in with Frank after round 3.

Cast size and models: Frank, 2026-11-27: 6 readers + disposition auditor per round; mixed providers (Claude Sonnet 5.5, Codex gpt-6.1-terra, Grok 4.7 drive the app; Claude Fable 5.2 for visual polish; Codex gpt-6.2-sol as keyboard reader and auditor). The models table has no row for driving a desktop app through a script; this choice should be added there from an agent-office session (one agent, one repository).

Materials check (step 0), 2026-11-27: all three CLIs ran drive.py inside their fences and read a screenshot correctly. The author ran dialogs, menus, Clean up, versions, Copy & Clear, Undo, Settings and the away/clipboard path through the driver. Driver faults found and fixed before any reader: inline steps read as a file name; shortcuts dead after a popup closed (the headless screen left no active window; Windows gives focus back).

## Revision before round 1 (commit 31625f9)
From Frank's notes on 0.4.0: header logo and wordmark removed; New, Drafts, Suggestions bordered; Suggestions pressed while the panel is open; one drawn chevron on every list and menu button; microphone glyph; faint dog in an empty draft; dog removed from the status strip. Found by the author's own screenshots and fixed: a narrow window with the Suggestions panel open cut off the dock's buttons ("opy & Clea"); the panel now makes way and the Suggestions button swaps it with the draft.

## Round 1, 2026-11-27, app at 31625f9 (driver and briefs in this folder at the round's commit)
Predictions (written before the round):
- Per fix: nobody hesitates over whether New, Drafts or Suggestions can be clicked; the microphone list is recognised as the microphone choice without a tooltip; nobody calls an arrow odd or misplaced; nobody mistakes the faint dog for a control or counts redundant dogs.
- Per round: 4 to 8 verified findings, mostly about words and small controls: "1:55 / take" not understood; the Purpose field cut to "Purpose (optio…" when the panel is open; the ↶ revert button not understood; the Clean up setup path from a fresh start; "Suggestions 0" with an empty panel taking room; dialogs judged on looks. No HIGH.
Cast: r1-dictate (Claude Sonnet 5.5, fresh start), r2-cleanup (Codex gpt-6.1-terra, a week of use), r3-returning (Grok 4.7, a week of use), r4-narrow (Claude Sonnet 5.5, 680 px, fresh), s1-polish (Claude Fable 5.2, every state, both themes, four widths), s2-keyboard (Codex gpt-6.2-sol, keyboard only). Briefs: r1/*.brief, copied into reports/r1/ after the round.
r4-narrow made no runs: it typed the driver command with relative paths, which its permission rule refused. A rerun was blocked by my own clean-up command. It moves to round 2 with a brief line asking for the command exactly as written.

Severity for this review: HIGH = blocks an everyday job, or changes the person's text without their asking. MEDIUM = a guess, hesitation or retry on an everyday job, or a clearly unfinished look on a main screen. LOW = minor polish.
Origin: a whole thing, so *untraced* unless a fix made it. Reaches: all *how it is used now* unless marked.

| # | Finding | Readers (their rating) | Tier | Ours | How checked | Done |
|---|---|---|---|---|---|---|
| F1 | Drafts list: previews not shortened, horizontal scrollbar, Delete pushed out of sight; deleting a draft blocked | r1, r3 (sure), s1 (#1, top) | 1 | HIGH | reproduced (driver shot) | fix |
| F2 | Hide on Suggestions (or the Suggestions button) moves focus to the title with its text selected; the next key replaces the draft title | s1 (#15, minor) | 1 | HIGH | reproduced: typing Z replaced the title | fix |
| F3 | A new draft's title is the real text "Untitled"; typing a title gives "UntitledMonday" | r1, s2 | 1 | MEDIUM | reproduced | fix |
| F4 | Purpose field cut to "Purpose (optio…" and a chosen purpose shows its tail; with versions the dock overflows its frame and no longer lines up with the status strip | r2, s1 (#2), s2 | 1 | MEDIUM | my screenshots + theirs | fix |
| F5 | At half a screen (680 px) New and Drafts disappear from the top bar | s1 (#3) | 1 | MEDIUM | read in source (hidden below 720 px) + screenshots | fix |
| F6 | Closed microphone list shows "Microphone (US"; tooltip says only "Microphone" | r3 (sure) | 1 | MEDIUM | reproduced | fix |
| F7 | Buttons show no keyboard focus mark | s2 | 1 | MEDIUM | read in source: no :focus rule for buttons | fix |
| F8 | Tab in the draft inserts a tab; nothing shows how to move focus out | s2 | 1 | MEDIUM | reproduced | owner decision (Tab moves focus or types a tab) |
| F9 | After Copy & Clear, Undo is offered for a few seconds only; Ctrl+Z still works but nothing in the window says so | r1 (job 5 failed) | 1 | MEDIUM | reproduced Ctrl+Z restoring the text | fix: Undo and Redo in the ☰ menu |
| F10 | Empty draft: Copy and Clean up stay enabled while Copy & Clear greys out | s1 (#7) | 1 | LOW | my empty-draft screenshot | fix |
| F11 | "Hide" and "Delete" are bare text, the only buttons without a border | s1 (#9) | 1 | MEDIUM (Frank's own concern: "hard to tell you can click") | screenshots | fix |
| F12 | Revert arrow ↶ small, faint, meaning unclear | s1 (#13); predicted | 1 | LOW | screenshots | fix: word "Revert" |
| F13 | Status strip grows 14 px when its progress bar shows; Record→Stop changes width and shifts the row | s1 (#14) | 1 | LOW | s1's measured screenshots | fix |
| F14 | Setup banner and Copied notice run edge to edge, unlike the inset cards, and differ from each other | s1 (#5) | 1 | LOW | screenshots | decline this round: cosmetic, one reader; revisit if raised again |
| F15 | Versions menu: a rule above its first item, uneven dot spacing | s1 (#10) | 1 | LOW | my versions screenshot | fix |
| F16 | Transcribing is green in the strip but amber in the pill | s1 (#16) | 1 | LOW | read in source | owner (taste): which colour |
| F17 | Settings: Model field has no example; heavy stock clear icon; only Close | s1 (#17) | 1 | LOW | screenshot | fix the Model example; rest taste |
| F18 | Words: "1:55 / take" guessed; "Copy" button vs "Copy all" in the menu; "LOCAL CPU", "Esc drops" | s1 (#18), r3 inferred 1:55; predicted | 1 for 1:55 and Copy | LOW | screenshots | fix 1:55 and Copy; rest taste |
| F19 | Enter in the title field does nothing | r1 | 2 | LOW | read in source: no handler | fix: Enter moves to the draft |
| F20 | Suggestion cards look like buttons but do nothing | s1 (#8) | 3 | — | — | taste, for Frank |
| F21 | At half width Suggestions replaces the whole window | s1 (#4) | 3 | — | my own design from the revision | owner |
| F22 | The pill shows over Dogspeak's own window while it is in front | s1 (#21), r1 | 3 | — | read in source: shows whenever recording | owner |
| F23 | Old title, versions and suggestions stay after Copy & Clear | s1 (#6), r1 | 3 | — | DESIGN.md records Clear keeps title and versions | declined: a recorded decision |
| F24 | Setup banner stays after Copy & Clear | s1 (#6) | 1 | — | the banner is still true | declined |
| F25 | Wants a side-by-side compare of versions | r2 | 3 | — | feature request | for Frank |
| F26 | Second take starts after a blank line | r1 | 3 | — | recorded spacing decision | declined |
| F27 | Two loud buttons side by side; top bar not centred at 1300 px | s1 (#19, #20) | 3 | — | taste | for Frank |

Tier 0, caused by the driver and rejected after checking the real behaviour: the pill caught clicks (r1, r3; on Windows it ignores the mouse); keys never reached Settings or the Drafts list (r3, s2; the driver sent them to the main window); Delete "stalled" (r3; the driver waited inside the confirmation box); a click on a microphone row failed (r3); combo pop-ups and tooltips in stock style (s1 #11, #12; the driver used Qt's Fusion style, Windows uses its own; check on Windows). s1's "the tool did not accept Ctrl+comma" is wrong: it works. All driver faults are fixed and each path was rerun.

Disposition audit (Codex gpt-6.2-sol, reports/r1/audit.md). Taken: F8 and F9 to HIGH; F1 to MEDIUM (the layout is the fault; the stall was the driver); F11 to LOW; F18's 1:55 wording to MEDIUM; F19 to tier 1; F14 fixed instead of deferred ("one reader" was no reason once checked); F17's save cue fixed; F20 to tier 1 MEDIUM and fixed by restyling the cards (no new action); F21 to tier 1 MEDIUM (I had been gentler with my own swap) and fixed by Frank's narrower-panel choice plus neutral empty-panel wording; F22 to tier 1 MEDIUM, fixed by Frank's choice; F23 to tier 1 MEDIUM, fixed by Frank's choice; F24 LOW, declined (the banner is still true and leads to Settings). Added from the audit: A1 background dictation also lands in the draft (tier 1, MEDIUM; Frank: keep, and say so: done); A2 after pressing Clean up the keyboard focus fell to the next control and Space dismissed a suggestion (tier 2; fixed by keeping focus in the draft, check in round 2); A3 r3 did not recognise the title box as the draft's name (tier 2, check in round 2); A4 r2 dismissed the wrong suggestion after Clean up replaced them (tier 2, check in round 2); A5 the audit's point that my tier-0 explanation for dialog keys was inaccurate is out of date: it read the readers' copy of the driver, made before the fix; the fixed driver sends keys to the focused field and both paths were rerun. Not taken: none.

Owner decisions, Frank 2026-11-27: Tab moves on (F8); narrower panel at half a screen (F21); pill only over other apps (F22); transcribing amber in both (F16); Copy & Clear copies and starts a new draft (F23); background dictation stays in the draft and the pill says so (A1).

Fixes: commit 887b05a. Also found by the author while checking the fixes: at half a screen the second dock row still cut "Purpose (optio…" and "Versi… of 2" (now Revert folds into the versions menu below 560 px); the strip, banner and dock started at different x (now all at the 12 px edge).

What happened against the predictions: New/Drafts/Suggestions as buttons, the microphone list, the chevrons and the dog all held (s1: "fixed"), except Hide and Delete, which I had not touched. Words and small controls were as predicted, but the count was far higher (26 rows, 2 HIGH), and the HIGHs were in places I had not predicted at all: the Drafts list and focus after Hide.
Believed, and wrong: "the narrow-window swap fixes the narrow window" (the audit and s1 showed it hides the tools the panel tells you to use); "Copy & Clear works" (it works, but two readers expected a fresh note and one could not get a cleared note back); "my driver is ready" (four driver faults reached readers: the pill caught clicks, keys went to the wrong window, a confirmation box froze a run, a list row click failed).

## Round 2, 2026-11-27, app at 887b05a
Predictions (written before the round):
- Per fix: r3 deletes a draft without guessing which Delete belongs to it; nobody's title is overwritten after Hide; r1 titles a new draft in one go; s2 leaves the draft with Tab and reaches every control with a visible focus mark; r1 gets a cleared note back from Drafts or Undo; the purpose field and the microphone name read in full at the default size; nobody clicks a suggestion expecting an action; nobody hesitates over "Up to 1:55 per take" or "Revert".
- Per round: 3 to 6 verified findings, mostly LOW. Likely MEDIUM candidates: the new Copy & Clear (empty "Untitled" drafts piling up in Drafts; surprise that the title changed); the two-row dock at the default size (a wide black Copy & Clear slab). No HIGH.
Cast: the same six personas as fresh readers on the same models (r4 now runs), plus a fix auditor (Codex gpt-6.2-sol) given only round 1's fixes (reports/round1-fixes.diff and the list in this ledger) and a copy it can drive. Brief change for all: "type the command exactly as shown", the fault that stopped r4.

Reports: reports/r2/. All seven ran (r4 for the first time). Runs: r1 5, r2 4, r3 20, r4 9, s1 14, s2 22, fix auditor 69. Origin labels: *fix1* = made or left by a round-1 fix; *untraced* otherwise.

| # | Finding | Readers | Tier | Ours | From | How checked | Done |
|---|---|---|---|---|---|---|---|
| G1 | Undo/Redo in the ☰ menu act while Clean up has the draft locked; the Clean up result then fails to save. They also stay enabled with no history | FA (#9) | 1 | HIGH | fix1 | FA's run with screenshots; read in source (no lock check) | fix |
| G2 | Clean up greyed out on an empty draft hides the setup path from a first-time user (no banner, no pointer to Settings) | r4 | 1 | MEDIUM | fix1 (F10) | read in source: disabled before setup is checked | fix: enabled while not set up |
| G3 | 680–739 px: the Suggestions button can light up while the panel stays hidden | FA (#22) | 1 | MEDIUM | fix1 | read in source: show_panel and the layout use different room tests | fix |
| G4 | At the default size with Suggestions open the strip hides "Enter stops · Esc cancels" | FA, s2 | 1 | MEDIUM | fix1 (two-row dock) | read in source | fix |
| G5 | With Dogspeak in front, "No speech detected" and "Cancelled" no longer show anywhere | FA | 1 | MEDIUM | fix1 (pill decision) | read in source | fix: say it in the notice bar |
| G6 | Closed microphone list still cut ("Microphone (US"); tooltip still "Microphone" | FA (#6), r3, s2 | 1 | MEDIUM | fix1 did not land | reproduced; the tooltip change was never made | fix: elide with …, size to contents, tooltip with the full name |
| G7 | No focus mark on the filled buttons (Clean up, Copy & Clear), the pressed-in Suggestions button, and the suggestion ✕ | FA (#7), s2 | 1 | MEDIUM | fix1 incomplete | read in source: focus border equals their own border | fix |
| G8 | Tab order jumps around (editor → dock → panel → header); s2 typed a title into Purpose | s2 | 1 | MEDIUM | untraced | read in source: order follows creation | fix: explicit order |
| G9 | Where to change the shortcut is hard to find: r3 failed the job (never opened ☰); s2 calls ☰ "unlabeled" | r3, s2 | 1 | MEDIUM | untraced | reports | fix: the shortcut in the status strip opens Settings |
| G10 | Dismissing a suggestion hands the keyboard to the title; Space then replaced it | s2 | 1 | MEDIUM | untraced (same trap as F2) | read in source | fix |
| G11 | The title box does not say it is the title (r1 guessed; r3 in round 1) | r1, r3 (r1) | 1 | MEDIUM | untraced | reports in two rounds | fix: hint "Draft title" |
| G12 | Idle status strip has an empty band under its text | s1 (#5) | 1 | LOW | fix1 (F13) | screenshot | fix: meter drawn in the bottom margin, equal padding |
| G13 | "Cleaning up…" is wider than "Clean up": the purpose field and version label shrink mid-task; the dock row is 3 px taller with versions | FA (#4), s1 (#8) | 1 | LOW | fix1 (wide busy) | screenshots | fix: fixed widths and heights |
| G14 | Disabled menu items look enabled (Copy all on an empty draft; the versions header) | FA (#10), s1 (#12) | 1 | LOW | untraced | read in source: no :disabled rule | fix |
| G15 | Transcribing: the moving meter stays green under the amber lamp | FA (#16), s1 (#17) | 1 | LOW | fix1 incomplete | read in source | fix |
| G16 | Model hint shows a Claude name under OpenRouter and DeepSeek | FA (#17) | 1 | LOW | fix1 | read in source | fix: neutral hint |
| G17 | A "Saved" pill from background dictation stays after you come back | FA (#21), s1 | 1 | LOW | untraced | report | fix: hide it when the window becomes active |
| G18 | Copy & Clear tooltip still says "clear this draft" | FA | 1 | LOW | fix1 | read in source | fix |
| G19 | Wide window, Suggestions hidden: banner and notice run wider than the strip and dock | FA (#14) | 1 | LOW | untraced | report | fix |
| G20 | Setup banner cannot be dismissed and stays over a fresh draft | s1 (#6), s1 r1 | 1 | LOW | untraced | screenshots | fix: ✕ on the banner |
| G21 | Hovering Copy & Clear washes it to near its disabled look | s1 (#9) | 1 | LOW | untraced | screenshot | fix |
| G22 | Line numbers sit about 3 px above their line | s1 (#11) | 2 | LOW | untraced | — | check, fix if true |
| G23 | Delete confirmation does not name the draft in its text (on Windows it is in the box's title bar) | r3 | 1 | LOW | untraced | read in source | fix: name it in the text |
| G24 | A chosen purpose shows its tail ("ıpt for an AI agent") | r4, r2 (r1) | 1 | LOW | untraced | report | fix: show its start |
| G25 | The shortcut field does not say how to change it | s2 | 1 | LOW | untraced | screenshot | fix: one sentence |
| G26 | Enter in the title sends typing into the hidden draft when the panel has swapped in | FA (#3) | 1 | LOW | fix1 | FA's run | fix |
Declined, with reasons: FA #2 Space re-toggles the focused Suggestions button (standard button behaviour); FA #13 the strip grows when a long Clean up message wraps at 440 px (wrapping is better than cutting); r3's tooltips overlapping controls (normal tooltip behaviour); s1 #2 Revert only in the versions menu when narrow (the round-1 decision, documented); s1 #7 Record's rank changes with layout, #14 bare ✕, #15 dark disabled contrast, #16 three dropdown idioms (taste, for Frank); s1 #10 shortcut field's stock clear icon (stock control, check on Windows); s1 #11 current-line highlight covers one visual line (standard editor behaviour); r4: choosing Claude fills Model with a suggestion, and typing appends (standard text field; the suggestion is right for most); s1 #1 the title field shows what fits at 680/440 (a text field scrolls; the microphone list now ends in …).
For Frank (tier 3): s1 #18 empty "Untitled" drafts collect in Drafts after Copy & Clear and New (predicted; changing it changes what is stored); r2 again wants a side-by-side compare of versions; s1 #13 the swapped panel at 440 px asks you to speak into a draft you cannot see.
Tier 0, driver: r4's "raw dictation was copied" and s1's "Ctrl+, did not open Settings" (after a dialog closed the headless screen left no window active, so Dogspeak believed it was in the background; Windows reactivates the window); s2's and s1's microphone list key errors (the driver's key path into an open list). Drafts dialog drawn as a slab without its frame (r1, s1 #3) and the stock look of the microphone pop-up (s1 #4) need a check on Windows.

Disposition audit (reports/r2/audit.md). Taken: G9, G10, G26 to HIGH; G13, G16, G17, G18, G25 to MEDIUM; G22 to tier 1 LOW (seen, then fixed); r4's appended model to tier 1 MEDIUM (fixed: a suggested model is selected on click; the owner choice of prefilling stays as it is); the 440 px swapped panel's instruction to tier 1 MEDIUM (fixed: its caption says how to get back to the draft); labels: G14, G17, G19, G24 are fix1 (left or newly exposed by round-1 fixes), G8 and G11 mixed (old, exposed by fix1). Added: Drafts missing at 440 px (tier 1 MEDIUM, fixed: New moves to ☰, the microphone shrinks to its glyph, Drafts stays); suggestions silently replaced by a new Clean up (r2 twice, tier 1 MEDIUM, fixed: a notice says so); "Esc drops" hint during transcribing (inside G4, fixed); s1's Ctrl+comma was the driver's key name (tier 0; the driver now accepts "comma"). Declined after the audit: the foreground "Saved" confirmation (the words appearing in the draft are the confirmation); the bare ✕ and the dark disabled contrast (LOW, taste, for Frank); the title field clipped at 440 px (LOW: a text field shows what fits; clicking scrolls it). Tier 2, to check on Windows: Drafts dialog frame and its 460 px width over a 440 px window; the microphone pop-up's look and keys; tooltip placement; focus after closing Drafts with Escape; the shortcut field's clear icon; native registration of a changed shortcut. Tier 0: the stand-in model's "Key accepted" for any model, its fixed suggestions, and the stray comma.

Fixes: see the commit after 3b8f302. Also found by the author while checking: the one-row dock never fits the dock's maximum width (clipped labels in a wide window with Suggestions hidden), so the dock now always has two rows; the Clean up notice shrank to its text when centred (now wrapped like the strip).

What happened against the predictions: the per-fix predictions mostly held (Delete, Undo, titles, purpose, "Up to 1:55" and "Revert" caused no hesitation; r1 finished every job first time). The per-round prediction did not: 1 HIGH and 9 MEDIUM before the audit, and 3 more HIGH after it, most made or left by my round-1 fixes. The predicted Copy & Clear risk (empty "Untitled" drafts) appeared, as taste.
Believed, and wrong: "the microphone fix is done" (the tooltip change was never written); "disabling Clean up on an empty draft is harmless" (it hid the setup path); "Enter in the title should go to the draft" (not when the draft is hidden); "the pill decision only removes a duplicate" (it also removed Cancelled and No speech detected).

## Round 3, 2026-11-27, app at e7ce91f
Predictions (written before the round):
- Per fix: r3 changes the shortcut (through the status link or ☰) without failing; s2 sees a focus mark on every stop and finds the Tab order sensible; nobody's title is overwritten; the microphone name reads in full or ends in "…"; nobody misreads replaced suggestions.
- Per round: 2 to 5 verified findings, mostly LOW; at most one MEDIUM from the newest pieces (the status link going unnoticed, or the notices feeling chatty). No HIGH. The fix auditor finds 1 to 3 problems made by round-2 fixes, none HIGH.
Cast: as round 2 (six personas as fresh readers, same models; fix auditor on round 2's fixes, reports/round2-fixes.diff). After this round: sort, audit, then check in with Frank before fixing.

Reports: reports/r3/. All seven ran. Runs: r1 5, r2 6, r3 17, r4 9, s1 11, s2 18, fix auditor 49. Fix auditor: 24 of 30 GONE, 5 STILL THERE in some state (all there before), 1 REPLACED (#28). *fix2* = made or left by a round-2 fix.

| # | Finding | Readers | Tier | Ours | From | How checked | Done |
|---|---|---|---|---|---|---|---|
| H1 | In Settings, Escape in the shortcut field is captured as the shortcut instead of closing Settings; pressing Test drops the keyboard into that field. (On Windows "Esc" alone would be refused with a message; the driver's stand-in accepted it) | s1 (#2), s2 | 1 | MEDIUM | untraced | read in source: QKeySequenceEdit takes Escape; Test disables itself, focus moves on; hotkeys.parse refuses a shortcut without Ctrl or Alt | fix |
| H2 | Esc during Clean up shows "Clean up done…"; a Clean up with no suggestions says nothing | FA (#28) | 1 | MEDIUM | fix2 | FA's before/after runs | fix |
| H3 | "Recording cancelled." / "Clean up done" stay on screen into the next take | FA, s1 (#16) | 1 | MEDIUM | fix2 | screenshots | fix: notices go when a take or Clean up starts |
| H4 | After Stop, the keyboard lands in the purpose box (Record greys out while transcribing) | s1 (#12) | 1 | MEDIUM | untraced | read in source | fix |
| H5 | After Clean up the keyboard is in the draft; s2, expecting to be on Clean up, tabbed into Copy & Clear | s2 | 1 | MEDIUM | fix2 | read in source | fix: back on Clean up when it finishes |
| H6 | Tab order breaks after a resize (the dock is rebuilt) | FA (#8) | 1 | LOW | fix2 incomplete | FA run | fix |
| H7 | Alt+Down does not open the microphone list: it is the window-wide "Move line down" | s2 | 1 | LOW | untraced | read in source | fix: line moving only in the draft |
| H8 | An unmarked Tab stop inside the Suggestions panel (its scroll area) | s2 | 1 | LOW | untraced | read in source | fix |
| H9 | Focus unmarked after closing Drafts with Escape | s2 (twice) | 2 | LOW | untraced | — | fix: back on the Drafts button |
| H10 | The status link also fires on right-click and on "No speech detected" | FA | 1 | LOW | fix2 | FA run | fix |
| H11 | Notices come in three builds (with ✕, with nothing, taller with Undo) | s1 (#4) | 1 | LOW | untraced | screenshots | fix: one height; banner stays above the draft by design |
| H12 | Pressed Suggestions shows a thick black focus ring, others blue | s1 (#11) | 1 | LOW | fix2 | read in source | fix |
| H13 | Words: "LOCAL CPU", "Bark" unexplained, "The note is kept in Drafts" (the word is draft) | s1 (#8) | 1 | LOW | untraced | read in source | fix |
| H14 | The ☰ menu opens to the right, 160 px past the window | s1 (#15) | 1 | LOW | untraced | screenshot | fix: open leftwards |
| H15 | Copy all is 3 px taller than its row; the purpose hint truncates at 440 px with versions | FA (#13 and tradeoffs), r4 | 1 | LOW | untraced / fix2 | FA measurement | fix: one height; "Purpose" alone when compact |
| H16 | The Undo notice after Copy & Clear goes in about 5 s | s1 (#6), r1 | 1 | LOW | untraced | — | fix: 10 s for that notice |
Declined: Clean up blue before setup, grey after Copy & Clear on a set-up draft (s1 #5: deliberate, before setup it explains the setup); title cut mid-letter at 440/680 (s1 #7, third round: a text field cannot end in …; for Frank); missing key with provider and model saved leaves Clean up grey on an empty draft (FA #2: rare; with text it explains); notices out of sight while the panel replaces the draft (FA #5: rare); the 440 px strip grows when Clean up's message wraps (FA #12, declined in round 2); Tab skips the inline clear icons (stock Qt); the reopened microphone list remembers the highlighted row (stock); the wider microphone list takes room from the title at 820 px (FA: the full name matters more).
For Frank (tier 3): the Drafts list as a drop-down under its button instead of a floating box (s1's top finding three rounds running); a side-by-side compare of versions (r2, three rounds running); Settings opening on OpenRouter rather than Claude (r4); Revert beside the versions menu feels doubled (r2, s1); four button treatments, two strong primaries (s1); Copy & Clear's name does not say the note is kept (r4).
Tier 0, driver: r3's Ctrl+Alt+D "typed a d" (the `key` step reaches only the window; a global shortcut is caught by Windows first, the `hotkey` step stands for it); the stand-in accepted "Esc" as a shortcut (the real one refuses it); s1's Drafts and the delete box opening over Settings (Settings is modal; the driver let clicks through it); the suggestions not fitting the draft (stand-in model); s1's run refused for writing the command with shell variables.

Disposition audit (reports/r3/audit.md). Taken: H5 and H1 to HIGH (an unintended Copy & Clear; on Windows, Escape in the shortcut field leaves Settings refusing to close until the shortcut is repaired); H6, H7, H8, H16 to MEDIUM; H9 tier 2 MEDIUM; H10 MEDIUM for opening Settings from "No speech detected"; H15 split: Copy all height LOW untraced, purpose clipping MEDIUM fix2 (also at 680 px). Declines reversed: missing key with provider saved (MEDIUM, fix2 incomplete); notices hidden while the panel replaces the draft (MEDIUM). Added: purpose easy to skip (r4, MEDIUM); the purpose arrow's place shifts when versions appear, s1 clicked Versions in two rounds (MEDIUM); suggestion cards still invite a click (MEDIUM, F20 recurring); r2's Revert/versions doubt and r4's Copy & Clear name doubt (MEDIUM, owner); microphone and provider pop-ups and the Drafts box to check on Windows; first-use doubts (how to stop, whether the title saved) as tier 2. Labels: H1 and H5 mixed (round-1 focus move plus round-2 Tab order and status link); H11 mixed.
Pattern: five HIGHs in three rounds (F2, G10, G26, H5, and H4 at MEDIUM) share one cause: when the control with the keyboard greys out or hides, Qt hands the keyboard to the next control, often the title. Fixed case by case each round. Check-in with Frank before round 3's fixes.

Check-in with Frank, 2026-11-27, after round 3's audit: "One rule, then round 4". Stakes updated: Frank uses Dogspeak mostly with the mouse and shortcuts, so findings that need Tab-and-Space-only use are rated one step lower from round 4 (method change: rounds 4+ are not directly comparable with 1–3 on keyboard findings). Purpose: keep the box and arrow (P1 declined by the owner). Suggestions: clicking does nothing; make them look plain (P3).

Round 3 fixes: commit 8d4fe22. The keyboard rule replaces the case-by-case moves (they stay, harmless). H5 after the rule: the keyboard is in the draft after Clean up, which suits mouse and shortcut use (Frank); declined to move it back onto Clean up. Driver: the key step now triggers the global shortcut when it matches; the stand-in registration refuses what Windows refuses; clicks outside an open dialog are blocked.

## Round 4, 2026-11-27, app at 8d4fe22
Predictions (written before the round): Per fix: no reader's key lands in a box they did not choose; Esc leaves Settings; nobody opens Versions when aiming at the purpose arrow; nobody clicks a suggestion expecting an action; r3 changes the shortcut and it records. Per round: 0 HIGH; 2 to 5 MEDIUM, mostly the Drafts box and the pop-ups (taste, for Frank) and first-use doubts; the fix auditor finds 0 to 2 problems from round 3's fixes. Keyboard-only findings rated one step lower (Frank).
Cast: as round 3, plus the fix auditor on round 3's fixes (reports/round3-fixes.diff).

Reports: reports/r4/. All seven ran. Runs: r1 5, r2 6, r3 15, r4 7, s1 12, s2 19, fix auditor 42. Fix auditor: 13 of 18 GONE, 1 STILL THERE (#4), 4 REPLACED (#1, #6, #9, #18). *fix3* = made or left by a round-3 fix. Keyboard-only findings one step lower (Frank).

| # | Finding | Readers | Tier | Ours | From | How checked | Done |
|---|---|---|---|---|---|---|---|
| I1 | Narrow window: Hide brings the draft back but leaves the keyboard on the Suggestions button; typing goes nowhere | FA (#1) | 1 | MEDIUM | fix3 (the rule picks its target too early) | read in source | fix |
| I2 | With a provider and model but no key, Clean up on an empty draft says "nothing to clean up yet" instead of asking for the key | FA (#18) | 1 | MEDIUM | fix3 incomplete | FA run; read in source (content checked before the key) | fix |
| I3 | The title box does not look editable (white fill and border like a button); r3 needed six runs to rename | r3; r1 (r2), r3 (r1) | 1 | MEDIUM | untraced | report; stylesheet gives fields and buttons one look | fix: a pencil mark in the box, select all on click |
| I4 | The "Copied" notice with Undo stays through the next take | s1 (#6), FA | 1 | MEDIUM | untraced (H3 cleared only notices without a button) | FA before/after | fix |
| I5 | Revert disappears after a resize, and on Hide | s1 (#2), FA (#4) | 1 | MEDIUM | fix3 | read in source: the resize path still asks for versions | fix |
| I6 | The empty "Untitled" draft from Copy & Clear tops the Drafts list; r1 opened it by mistake | r1; s1 (r2 #18) | 1 | MEDIUM | consequence of Frank's Copy & Clear choice | report | fix: empty drafts list last, marked "Empty draft" |
| I7 | The purpose arrow still shifts 12 px when "No versions yet" becomes "Version 2 of 2"; at 440 px "No ver…ns yet" | FA (#4), s1 (#9) | 1 | LOW | fix3 | FA measurement | fix: fixed width, "No versions" |
| I8 | Drop-down lists (microphone, provider) unstyled: tight rows, double frame | s1 (#1, fourth round) | 1 | LOW | untraced | stylesheet has no item padding | fix: rows like the menus |
| I9 | Tooltips are system pale yellow, also in dark mode | s1 (#4, fourth round) | 1 | LOW | untraced | stylesheet has no QToolTip rule | fix |
| I10 | Dark mode: disabled and enabled buttons differ only in text | s1 (#10) | 1 | LOW | untraced | screenshots | fix |
| I11 | "Copy all" gives no confirmation | r4 | 2 | LOW | untraced | read in source | fix: a short notice |
| I12 | At the 20-version limit a Clean up says nothing | FA (#6) | 1 | LOW | fix3 | read in source (counts versions) | fix: compare the newest version |
| I13 | With the Copied notice up, Tab reaches its Undo only after the dock | FA (#9), s2 | 1 | LOW (keyboard) | fix3 | FA run | fix |
| I14 | Backspace/Delete in the shortcut field become the shortcut; its clear ✕ is not on the Tab route | s2 | 1 | LOW (keyboard) | untraced | report | fix: they clear the field |
Declined: Clean up blue before setup, grey on a set-up empty draft (s1 #5, again; deliberate, recorded); notices in two places (s1 #7: the setup banner belongs to Clean up above the draft, feedback sits by the buttons); the stock clear icon and right-click menu (s1 #8, #11: stock controls, check on Windows); Tab inside Drafts reaching Delete (s2: Delete asks first); purpose kept across drafts (r4: a remembered setting by design); a chosen long purpose clipped at its end at 440 px (r4: its start shows); Ctrl+Alt+Esc captured then refused (FA: refused with a reason).
For Frank (tier 3, standing): compare versions side by side (r2, four rounds); the Drafts list as a drop-down under its button (s1, four rounds; its frame to check on Windows); Settings opening on OpenRouter (r4); a first-run hint for setting up Clean up (r4); Copy & Clear the loudest control, badge styles, Hide beside the Suggestions button (s1, taste).
Tier 0: the Drafts "halo" (no window frames here; check on Windows); r1's pill over the dock (small screen); stand-in suggestions.

Disposition audit (reports/r4/audit.md; a second run was started by mistake on a misread status and stopped). Taken: I1 to HIGH (fixed); I7 split (moving arrow MEDIUM, pre-existing, fixed; clipped label LOW); I11, I12 to MEDIUM (fixed); Backspace/Delete capture MEDIUM (fixed); I5 LOW; I6 origin: the round-1 Copy & Clear implementation. Added and fixed: dismissing a suggestion left the keyboard on Hide (MEDIUM; now the draft); Ctrl+Alt+Esc captured (MEDIUM; any Escape now leaves); the Drafts box wider than a 440 px window (LOW; capped). Added, for Frank: understanding versions without a compare view (MEDIUM, with the standing compare-view proposal); finding setup by pressing Clean up first (MEDIUM, with the first-run hint proposal); guessing that the purpose arrow opens presets (MEDIUM; Frank chose to keep the box and arrow). Recorded LOW, declined: tooltip over the Ready line; dialogs covering content; long Tab paths (keyboard, one step lower); a reader waiting for a take to stop on its own (tier 2; the strip says Enter stops). Windows checks still open: the Drafts frame, pop-up placement, native tooltip and clear-icon look, native shortcut registration.

Trend after audits (HIGH / MEDIUM): round 1 3 / 12; round 2 4 / 17; round 3 2 / 16; round 4 1 / 9 (all fixed or with Frank). Plan agreed with Frank at the check-in: one more round after round 3, so round 4 is the last full round. A fix auditor checks round 4's fixes; then the work goes to Frank to try on Windows.

## Fix audit of round 4's fixes (Codex gpt-6.2-sol), reports/r5/
11 of 16 GONE. Fixed afterwards and checked by the author (driver screenshots and tests): Hide by mouse in a narrow window left the keyboard on the Suggestions button (Hide never takes it; now the draft gets it); the fixed-width versions button lost its border at 440 px (now only fixed when there is room); drop-down row padding had no effect (Qt needs a plain list view for it); the title's pencil room cut short titles at 440 px (no pencil in a narrow box). Declined: tooltip colours "reversed" (the brief misdescribed them; dark tooltips in light mode and light in dark is the design); after dismissing a suggestion in the swapped panel the keyboard stays on Hide (the draft is hidden there, by design); Copy all's notice out of sight in the swapped panel (rare, LOW); a Clean up finishing while you are on another draft shows no notice (there before this review, LOW).

## Close, 2026-11-27
Stopped by the plan agreed at the check-in (one round after round 3), not by the two-clean-rounds rule: round 4 still had one HIGH (fixed) and MEDIUMs (fixed or with Frank). Trend after audits, HIGH / MEDIUM: 3/12, 4/17, 2/16, 1/9.
With Frank: compare versions side by side (four rounds); the Drafts list as a drop-down under its button; Settings opening on Claude; a first-run hint for setting up Clean up; Copy & Clear's weight, badge styles, Hide beside Suggestions (taste).
To check on Windows (the driver cannot): the Drafts box frame; the microphone and provider pop-ups; native tooltips and the shortcut field's clear icon; that a changed shortcut really records; focus after closing dialogs.
The Linux (GTK) window has none of this revision yet.

## Mistakes the next author will make
- Trusting the driver. Seven driver faults reached readers over four rounds (clicks caught by the pill, keys to the wrong window, a frozen confirmation box, a list row that would not click, no active window after a dialog, a global shortcut typed into the window, clicks through a modal dialog). Before each round, drive every path the briefs ask for yourself.
- Patching keyboard focus case by case. Five HIGHs in three rounds were one cause: Qt hands the keyboard to the next control when the focused one greys out or hides. Look for the rule first.
- Rating your own fixes' side effects LOW. The auditor raised them every round; write the fix's blast radius into the prediction.
- Believing a fix landed because the code was written: one tooltip change never was.
- Misreading a background task's output file: a count printed by my own command looked like an exit code, and a second audit was started for nothing.
