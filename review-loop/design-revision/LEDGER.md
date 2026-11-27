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
