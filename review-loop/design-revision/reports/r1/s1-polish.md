# Dogspeak visual review: polish and consistency

**Verdict:** the main window in its resting states looks like one carefully made thing, in light and dark. It stops looking finished in the Drafts list, the bottom toolbar once a draft has versions, the two notice bars, and the half-width layout.

I did 20 runs and opened about 45 of the 60 screenshots. Paths below are relative to `/home/frank/.cache/dogspeak-review/r1/s1-polish/shots/`.

## Findings, ranked by trust cost

| # | Finding | Screenshot | Kind |
|---|---|---|---|
| 1 | **Drafts list is clipped at default size.** Rows don't shorten their preview text, so the list gets a horizontal scrollbar and the per-row "Delete" is pushed out of sight. The scrollbar is the stock grey one. The dialog has no edge of its own, so it reads as a box floating over the text. | `drafts/drafts.png`, `dstates/drafts.png`; compare `halfstates/opendraft.png`, where it fits | Unfinished |
| 2 | **Bottom toolbar overflows its own frame once a draft has versions.** The frame is x 81–783 on a fresh draft, 79–785 with versions, and 74–790 while Clean up runs; the status bar above stays at 81–783, so the two edges no longer line up. Inside, "Purpose (optio…" is truncated, and during Clean up "Versi… of 2" is truncated and the Purpose field's right edge is cut by its arrow button. At 440 wide the version box runs into the frame border. | `used/ready.png`, `clean/cleaning.png`, `dstates/cleaning.png`, `narrowstates/cleaning.png` | Unfinished |
| 3 | **At half width, New and Drafts vanish from the top bar** with a blank gap left where they were. They are only reachable through ☰. The title and "System defa" are cut mid-letter with no ellipsis. | `sizes/half.png`, `dsizes/half.png`, `sizes/narrow.png` | Unfinished |
| 4 | **At half width, Suggestions replaces the whole window.** The draft, status bar and Record all disappear; at default size it is a side panel. | `halfstates/suggbtn.png` | Unfinished |
| 5 | **The two notices are drawn differently from everything else and from each other.** "Clean up needs a model provider" sits at the top with a hard rule underneath; "Copied and cleared" sits at the bottom with a green rule on top. Both run edge to edge while the status bar and toolbar are inset rounded cards, and their buttons end at x 786 against the cards' 783. | `rec/cleanup-notset.png`, `copyclear/notice.png` | Unfinished |
| 6 | **Stale state after Copy & Clear.** The "needs a model provider" notice stays, so both notices show at once. On the used draft the old title, "Version 2 of 2" and both suggestions remain over an empty page. | `dnotice/copied.png`, `copyclear/notice.png` | Unfinished |
| 7 | **Empty-draft buttons disagree.** Copy & Clear greys out, but Copy and Clean up stay fully live. | `first/ready.png`, `copyclear/later.png` | Unfinished |
| 8 | **Suggestion cards look like buttons but do nothing when clicked.** They share the white fill, border and radius of New and Copy; only the small × acts. | `sugg/click-card.png` | Unfinished |
| 9 | **"Hide" and "Delete" are bare bold text** with no border or fill, the only buttons drawn that way. Both work. | `used/ready.png`, `halfstates/opendraft.png` | Unfinished |
| 10 | **Versions menu has a stray rule above the first item**, with nothing above it to separate. The dot spacing in each row is also uneven ("Version 3 (showing)  ·  Clean up · General purpose"). | `clean/versions.png`, `dstates/versions.png`, `narrowstates/versions.png` | Unfinished |
| 11 | **Microphone and Provider dropdowns use a different popup style from the menus.** They are square, open on top of their own field, outline the first row, and show a doubled bottom line. The mic list also covers the Suggestions button. | `drafts/mic.png`, `dnotice/mic.png`, `fsettings/provider.png` | Unfinished |
| 12 | **Tooltips are stock pale yellow with a black border**, in both themes, against a warm grey palette. | `sugg/hover-undo.png`, `sugg/hover-menu.png` | Unfinished |
| 13 | **The revert arrow (↶) is tiny and faint** in a button the size of its neighbours. It is the one arrow that still looks bad. | `used/ready.png`, `dused/ready.png` | Unfinished |
| 14 | **Layout jumps between states.** The status bar is 14 px taller when it has a progress strip, so the text shifts down during warm-up, recording, transcribing and Clean up. Record→Stop narrows the button and slides the Purpose field left. | `first/t0.png` vs `first/ready.png`; `rec/rec.png` | Unfinished (minor) |
| 15 | **Focus jumps to the title field with all text selected** after pressing Hide or the Suggestions toggle. | `sugg/hover-menu.png`, `halfstates/suggbtn.png` | Unfinished (minor) |
| 16 | **Status colours disagree between window and pill.** Transcribing is green in the window bar but has an amber dot in the pill. | `rec/trans.png` | Unfinished (minor) |
| 17 | **Settings small things.** The shortcut field's clear icon is a heavy black stock glyph. "API key" has placeholder text but "Model" is blank. There is only "Close", so it is unclear whether changes are saved. | `fsettings/settings.png`, `dstates/settings.png` | First two unfinished; third taste |
| 18 | **Wording that made me stop.** "1:55 / take" (I inferred a per-recording limit), the "LOCAL CPU" badge, "Esc drops", and "Copy" on the button against "Copy all" in the menu. | `first/ready.png`, `rec/trans.png`, `drafts/menu.png` | Taste, except the Copy naming |
| 19 | **Two loud buttons side by side.** Blue Clean up sits next to solid black (white in dark) Copy & Clear, and at narrow widths Copy & Clear is the largest thing in the window. | `used/ready.png`, `sizes/narrow.png` | Taste |
| 20 | **At 1300 wide the text column centres but the top bar stays left-aligned**, so the title field and the draft don't share an edge. | `sizes/large.png` | Taste |
| 21 | **The pill sits on top of Clean up, Copy & Clear and Copy** while Dogspeak itself is in front, repeating what the status bar already says. | `rec/rec.png`, `rec/done.png` | Taste (partly this copy's small screen) |

Nothing wrong: the ☰ menu, the purpose menu, the Settings layout, and dark mode generally. Dark mode had no problems of its own; every finding above appears identically in both themes.

## The three things that look best

1. **The status bar** (`first/t0.png`, `rec/rec.png`, `clean/cleaning.png`). One shape with a badge, a sentence, a hint and a timer, recoloured per state: amber, red, green, blue. The "↗ EXTERNAL · CLAUDE" badge, with "Sending this draft to Claude (Anthropic)…", says exactly when text leaves the machine. This is the biggest trust-builder in the app.
2. **The two-row toolbar at narrow widths** (`sizes/narrow.png`, `dsizes/narrow.png`). It reflows deliberately, with Record and Copy on top and the Clean up group below, and looks designed for that width. The default-width toolbar should behave as well as this one.
3. **The palette and its dark twin** (`used/ready.png` vs `dused/ready.png`). Warm paper tones, one blue accent, consistent radii and chevrons, and a dark theme that is a real counterpart, not an inversion. The Settings dialog shares it, with plain-language notes on where the key is kept.

## The owner's three worries

- **Controls that don't look clickable:** still true for "Hide" and "Delete" (#9). The opposite problem is new: suggestion cards look clickable and aren't (#8). Everything else reads clearly as a button or field.
- **Arrows:** the dropdown chevrons are now consistent and centred everywhere I looked. Only the revert arrow is still poor (#13).
- **Too many dog logos:** fixed. There is one faint watermark, only on an empty draft, and it disappears once there is text (`first/ready.png`, `rec/done.png`).

## Hesitations, guesses and retries

- **Suggestion card** (`sugg/click-card.png`): I clicked it expecting it to insert or highlight something; nothing happened.
- **Drafts list** (`drafts/drafts.png`): I took it for a broken popup. I only understood it was a dialog with Delete buttons after seeing it at half width.
- **"1:55 / take"** (`first/ready.png`): I guessed its meaning.
- **Half-width Clean up** (`halfstates/notset.png`): my retry cost. I aimed at Clean up using the one-row position and hit the Purpose field, because the bar had reflowed.
- **Settings shortcut**: the tool did not accept my key name for Ctrl+comma, so I opened Settings through ☰. That is a tool issue, not Dogspeak's.

## Not checked

- **Never run:** the "not set up" notice at half and narrow widths, Import audio file, Esc-cancel during recording or Clean up, Settings at narrow widths, and any error states.
- **Captured but not opened:** dark transcribing, dark at 1300 wide, narrow transcribing, half-width warming up, the dark purpose menu, the pill during recording and transcribing while away, and the suggestions-hidden and after-dismiss shots.
- **Test button:** it reported "Connected · Key accepted · Model found" with an empty key and model. I took that as the stand-in accepting anything, not a fault.
