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
