# Dogspeak visual review

**Verdict:** the main window looks like one carefully made thing in both themes and at all four sizes, but three kinds of popup (dropdown lists, tooltips, the Drafts list) look like they came from a different app. Those popups, plus a Revert button that comes and goes, are what cost trust.

Coverage: 12 runs, all states you listed, in light and dark, at 1040×720, 1300×770, 680×770 and 440×770. I could not zoom into screenshots (the crop tool was blocked), so every judgement is at 1:1 and I make no claims about 1px offsets. Screenshot paths are relative to `/home/frank/.cache/dogspeak-review/r4/s1-polish/shots/`.

## Findings, ranked by trust cost

| # | Finding | Kind | Screenshots |
|---|---|---|---|
| 1 | Dropdown lists are unstyled and overflow their control | Unfinished | `menus/mic.png`, `dark1/mic.png`, `half/narrow_mic.png`, `settings2/provider.png`, `dark3/provider.png` |
| 2 | Revert button is sometimes shown disabled, sometimes missing | Unfinished | `first/start.png` vs `menus/sugg_hidden.png`, `dark3/large.png` |
| 3 | Drafts list floats unanchored, with a rectangular halo | Unfinished (halo may be this copy) | `used/drafts.png`, `dark2/drafts.png`, `large/drafts.png`, `narrow/drafts.png` |
| 4 | Tooltips are system pale-yellow, including in dark mode | Unfinished | `dark1/tooltip.png`, `rec/hovercopy.png` |
| 5 | Clean up looks ready on an empty draft at first launch, disabled on an empty draft later | Unfinished | `first/start.png` vs `used/copyclear.png` |
| 6 | "Copied" notice with Undo never leaves | Unfinished | `dark2/away_rec.png`, `dark2/away_done.png` |
| 7 | Notices appear in two different places | Unfinished | `rec/cleanup_unset.png` vs `used/cleaned.png` |
| 8 | Clear icon in the shortcut field sits low and is a different style | Unfinished | `settings/settings_fresh.png`, `dark1/settings.png` |
| 9 | "No ver…ns yet" and a clipped title at small sizes | Unfinished | `narrow/copyclear.png`, `half/start.png` |
| 10 | Disabled and enabled buttons are hard to tell apart in dark | Unfinished, mild | `dark1/rec.png`, `dark3/large.png` |
| 11 | Right-click menu mixes two conventions | Unfinished, minor | `menus/ctx.png` |
| 12 | Copy & Clear is the loudest control on screen | Taste | `used/start.png`, `dark1/unset.png` |
| 13 | Status badges mix outlined and filled styles | Taste | `first/start.png`, `rec/rec2.png` |
| 14 | Two controls close the Suggestions panel | Taste | `used/start.png` |

1. **Dropdown lists.** The microphone and Provider lists are square, double-framed boxes with tight rows, unlike the padded ☰, purpose and versions menus.
   - The mic list is wider than its control and covers the Suggestions button.
   - At 440 wide it runs past the window edge and covers both Suggestions and ☰.
   - The Provider list opens on top of its own field.

2. **Revert.**
   - On a fresh start at the default size it is shown greyed out.
   - Press Hide on the Suggestions panel and it disappears, though the row got wider.
   - It is also missing at 1300 wide after the window has been narrow, and at 680 and 440.
   - With versions present it stays put (`large/used_hidden.png`).

3. **Drafts list.**
   - It opens in the middle of the window rather than under the Drafts button, and the button shows no pressed state.
   - It is a fixed tall box that is mostly empty with three drafts.
   - A flat rectangle surrounds it, blanking the editor text and the Suggestions panel edge, and sticking out past both sides of the window at 440. This may be a shadow margin this copy cannot draw transparently; check it on Windows.
   - On a fresh start it offers Delete on the single empty "Untitled" draft (`menus/drafts_empty.png`).

4. **Tooltips.** Black text on pale yellow with a hard black border. In dark mode it is the brightest thing on screen.

5. **Clean up on an empty draft.** At first launch it is solid blue beside a greyed Copy & Clear. After Copy & Clear in the used state it is greyed out. Same empty draft, two different promises.

6. **Copied notice.** It was still showing after 4 seconds (`used/copyclear_later.png`), then through a new recording, transcription and new text arriving. An Undo button beside new text makes it unclear what Undo would undo. It also has no ×, unlike the amber notice.

7. **Notice position.** "Clean up needs a model provider" appears at the top under the status bar, with a ×. "Clean up done" and "Copied" appear at the bottom above the buttons, without one. The top one pushes the text down and the bottom ones shift the dog.

8. **Clear icon.** It nearly touches the field's bottom border instead of being centred on the text. It is a heavy filled circle, whereas every other × in the app is a thin bare cross.

9. **Small sizes.** At 440 the versions button reads "No ver…ns yet", cut in the middle. The draft title cuts mid-letter ("Bug report f") at 680 and 440. The New button also disappears at 440, though "New draft" stays in ☰.

10. **Dark disabled state.** Disabled buttons differ from enabled ones almost only in text brightness. In light mode the fill changes too, and it reads instantly.

11. **Right-click menu.** The standard items have underlined letters and title case ("Select All"). Dogspeak's own items have neither ("Move line up").

12. **Copy & Clear weight.** Solid black in light and solid cream in dark, it outweighs Record and Clean up. That is defensible if it is the job's finish line.

13. **Badges.** STANDBY is outlined; ON AIR, WARMING UP, ON THIS PC and EXTERNAL are filled. It reads as "idle versus active", so I would leave it.

14. **Suggestions toggles.** The toolbar button and the panel's Hide button do the same thing, side by side.

## The owner's three worries

- **Controls that do not look clickable:** fixed in light mode. Every button has a fill, border and bold label, and disabled ones are clearly greyed. It is weaker in dark (finding 10). The suggestion rows look like plain text, which is right, since only the × acts.
- **Arrows:** the chevrons on the mic, purpose, versions and Provider controls are one consistent shape, weight and alignment at every size and in both themes. Nothing is out of line. The only misaligned glyph is the shortcut field's clear icon (finding 8).
- **Too many dog logos:** no longer true. There is one faint dog, only in an empty draft, and it goes as soon as there is text. None appear in menus, Settings, notices or the pill.

## The three things to protect

1. **The status strip.** One fixed place carries a coloured badge, a plain-language state, the key hint and a timer, with a segmented bar and a tint per state: amber for local work, red for recording, blue for sending out. "↗ EXTERNAL · CLAUDE" against "ON THIS PC" tells you where your words are without reading a sentence (`used/cleaning.png`, `rec/rec2.png`, `rec/trans.png`).
2. **The palette and its dark twin.** Warm paper greys with three accent colours used only for meaning. Dark is a true counterpart, not an inversion with leftovers; the styled menus, notices and Settings all carry over (`dark2/cleaning.png`, `dark3/versions.png`).
3. **How the layout holds at every size.** The draft column stays centred at a readable width at 1300. At 440 the mic control shrinks to an icon, the hint text drops, and Suggestions becomes a full page with rewritten instructions. Nothing overlaps or clips in the main window itself (`large/start.png`, `narrow/start.png`, `half/narrow_sugg.png`). The recording pill belongs here too: same vocabulary, small and calm (`dark2/away_rec.png`).

## Runs and hesitations

| Task | Runs |
|---|---|
| Fresh start: warm-up, ready, record, transcribe, Clean up not set up | 2 |
| Menus, dropdowns, tooltips, hiding Suggestions | 1 |
| Used state: drafts, versions, Clean up, Copy & Clear | 1 |
| Settings (fresh and used) | 2 |
| Dark mode | 3 |
| Narrow, half and large sizes | 3 |

- **Revert missing (`menus/sugg_hidden.png`):** I first thought I had misremembered the button, and needed two later runs to confirm it comes and goes.
- **Drafts halo (`used/drafts.png`):** I could not tell whether it is Dogspeak or this copy, and still cannot.
- **Other sizes:** I used the keyboard shortcuts from the ☰ menu instead of clicking, because button positions move. A newcomer would click.
- **Stand-in content:** after Clean up, the suggestions were about "release notes" on a sign-up bug draft (`used/cleaned.png`). I took this to be stand-in content and did not count it.
- No step had to be retried.

## Not checked

- Import audio file.
- Hover and pressed states of buttons (the pointer is not drawn).
- Settings at the large size.
- Recording and transcribing in dark at the small sizes.
- The error states of Test in Settings.
- Anything needing magnification.
