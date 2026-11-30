# Dogspeak visual review

**Verdict:** at the default size, in both themes, this looks like one carefully made thing. Trust drops at half and narrowest widths, and in two pop-ups (drafts list, microphone list) that look like a different, less finished app.

Screenshot paths are relative to `/home/frank/.cache/dogspeak-review/r2/s1-polish/shots/`.

## Findings, ranked by trust cost

| # | Finding | Screenshot | Kind |
|---|---|---|---|
| 1 | **Top bar breaks when narrow.** The title is cut mid-letter with no ellipsis ("Bug report f") at 680 and 440. At 440 the microphone name is cut too ("System def"), and New and Drafts vanish. | `sizes1/half.png`, `sizes1/narrow.png` | Unfinished |
| 2 | **Revert disappears at 680 and 440.** It sits beside Clean up at default size and is only in the versions menu when narrower. | `used1/start.png` vs `sizes1/half.png` | Unfinished |
| 3 | **Drafts list sits in an opaque slab.** The slab covers neighbouring text ("Say which phones you tried" becomes "you") and at 440 pokes about 10 px outside the window on both sides. The list is not anchored to the Drafts button and is mostly empty. This may be a shadow margin this copy cannot draw transparent; check on Windows. | `half1/drafts.png`, `narrow2/drafts.png`, `used1/drafts.png` | Unfinished |
| 4 | **Microphone list is styled differently from every other menu.** It opens on top of its own control, covers the Suggestions button, boxes the first row and has a stray line at the bottom. Same in dark. | `fresh2/micmenu.png`, `dark1/micmenu.png`, `narrow1/mic.png` | Unfinished |
| 5 | **Ready banner has a dead strip under its text.** Busy states fill that strip with the progress bar; at rest it stays empty, so "STANDBY / Ready" sits high in its box. This is on screen most of the time, at every size. | `first/start.png` vs `rec/rec2.png` | Unfinished |
| 6 | **"Clean up needs a model provider" notice goes stale.** It stays after Copy & Clear, above an empty draft, with no way to dismiss it. | `dark1/copyclear.png`, `narrow2/copyclear.png` | Unfinished |
| 7 | **Record changes rank with layout.** With the panel shown at default size it is the widest button. With the panel hidden, or at 1300, the bar becomes one row and Record is the smallest. | `used1/start.png` vs `used2/hidden.png`, `sizes1/large.png` | Unfinished (inconsistent with itself) |
| 8 | **Bottom bar jitters.** "Cleaning up..." is wider than "Clean up", so the Purpose field shrinks and its chevron moves about 30 px mid-task. The whole bar also sits 3 px higher in a used draft than a fresh one. | `used2/cleaning.png` vs `used1/start.png`; `first/start.png` | Unfinished |
| 9 | **Hovering Copy & Clear washes it out.** The black primary button turns grey-brown, close to the disabled look. The tooltip is the stock yellow box with a black border, off-palette, and covers Clean up. | `half1/hovercc.png` | Unfinished |
| 10 | **Settings shortcut field.** The clear icon is a heavy filled circle sitting low in the field, unlike the thin × elsewhere. Form labels sit about 2 px above their field text. Judged at normal size only. | `settings1/settings.png`, `dark2/settings.png` | Unfinished |
| 11 | **Editor line numbers sit about 3 px above the text.** The current-line highlight also covers only the last wrapped row of a paragraph, not all of it. | `used1/start.png`, `used2/cleaned.png` | Unfinished (small) |
| 12 | **Versions menu.** The header "Versions of this draft (last 20 kept)" is drawn exactly like a clickable item. The current version is marked by the word "(showing)", not a tick. "Revert to the previous version" duplicates the Revert button beside it. | `used1/purposemenu.png` (shows the versions menu), `narrow1/versions.png` | Unfinished (header); the rest is taste |
| 13 | **Suggestions at 440 replace the whole draft.** The panel says "Speak missing details into your draft" but there is no Record button on that screen. | `narrow1/sugg.png` | Matter of taste |
| 14 | **Suggestion × is a bare glyph at rest.** It only gets a button box on hover. | `used1/start.png` vs `half1/awayrec.png` | Matter of taste |
| 15 | **Dark mode: enabled and disabled buttons are close.** New (enabled) and Copy all (disabled) differ only in text brightness. | `dark1/ready.png` | Matter of taste |
| 16 | **Three dropdown idioms in one window.** A combo box (microphone), a detached square chevron (Purpose) and a button with a chevron inside (Version). | `used1/start.png` | Matter of taste |
| 17 | **Transcribing mixes colours.** Amber "LOCAL CPU" badge with a green bar, where every other state uses one colour. | `rec/trans.png` | Matter of taste |
| 18 | **Drafts list after Copy & Clear.** Two rows both called "Untitled", one an empty draft with its own Delete button. | `narrow2/drafts.png` | Matter of taste |

Nothing wrong found in: the hamburger menu, the purpose menu, the Copy & Clear notice with Undo, the recording and Clean up banners (they wrap cleanly at 440), and light/dark parity at default size.

## The three things that look best — protect these

1. **The status banner.** One slot, one shape, and colour does the talking: green outline for ready, orange "ON AIR", blue "↗ EXTERNAL · CLAUDE" with "Esc cancels". The external badge tells you your text is leaving the computer at the moment it does, which is the biggest trust-builder in the window (`rec/rec2.png`, `used2/cleaning.png`).
2. **Buttons that light up only when they apply.** In an empty draft only Record is live. Once there is text, Copy & Clear turns solid black and Clean up blue; while recording, Stop is the only orange thing on screen. You can read what to do next without reading labels (`first/start.png` → `rec/text.png` → `rec/rec2.png`).
3. **Dark mode and the floating pill.** Dark is a real second design: the primary inverts to white, tints are re-mixed, the watermark is re-toned. The pill ("ON AIR 0:01 / 1:55 · Enter stops · Esc cancels", then "Saved · paste with Ctrl+V") is the most polished object in the app (`dark1/unset.png`, `half1/awayrec.png`, `half1/awaydone.png`).

## The owner's three worries

- **Controls that don't look clickable:** mostly fixed. Buttons have fills and borders and disabled states are clearly flat. What remains is the bare suggestion × (#14), the washed-out hover on Copy & Clear (#9), and the faint enabled/disabled difference in dark (#15).
- **Bad or misaligned arrows:** fixed. Every chevron I saw is the same glyph, same weight, centred in its control, in both themes and all sizes. The new weak spot is what the microphone arrow opens (#4), not the arrow.
- **Too many dog logos:** fixed. There is one faint watermark, only in an empty draft, and it disappears when text arrives. None in Settings, menus, the drafts list or the pill.

## Runs and hesitations

14 runs in total: 6 for default size in light, 2 for dark, 6 for the other sizes.

- **`fresh2/purposemenu.png`:** Escape did not close the microphone list (the tool reported an error), so my next click only closed it and the purpose menu never opened. Retried in `used2`.
- **`used1/purposemenu.png`:** I clicked where the Purpose chevron was on a fresh start and got the versions menu, because the bottom row re-lays out once a draft has versions.
- **`used2/settings.png`:** Ctrl+, did not open Settings. I retried through the menu (`settings1`). I can't tell whether the shortcut or the tool's key name failed.
- **`fresh2/copyclear.png`:** I first read the "Saved" pill and the green "Copied" notice as two notices for one action. The pill was left over from the dictation two seconds earlier, and it sat on top of Clean up.
- **`sizes1/narrow.png`:** I looked for Drafts, found it gone, and guessed "Open a draft…" (Ctrl+O) in the menu.

## Not checked

- Zoomed crops for #10 and #11: the crop command was refused, so both are judged at normal size.
- Clicking a suggestion card, the Test button, Delete in the drafts list, Import audio file, and Settings at 680 and 440.
- Half-width (680) and large (1300) were checked in one theme each; 440 got both.
- I saved but did not open: the dark warm-up, transcribing, menu and purpose-menu shots, the 440 hamburger and purpose menus, and the title-field hover.
