**Run 11 (last/) — findings**
- `last/settings.png` → `tested.png` → `delete.png`: **pressing Test moves keyboard focus into the "Record / stop" shortcut field** (blue ring moves from Provider to that field). I then pressed Escape to close Settings, and the field recorded **"Esc" as the new global shortcut** instead of closing. Esc is also the key that cancels a recording. I did not intend this and nothing warned me.
- `last/delete.png`, `large_drafts.png`: with Settings still open, the Drafts list and the delete confirmation drew on top of it and of each other. That may be my driving tool clicking through a dialog that Windows would block, so low confidence — but the pile-up is what I got.
- `last/tested.png`: the Test result ("Connected · Key accepted · Model found", green, in place of the hint) is clear and well placed.
- `last/delete.png`: the delete confirmation is well worded and Cancel is the default.

---

# Report

The window looks like one carefully made thing with one badly unfinished popup: the Drafts list. Fix that and the two drop-down lists, and most of what remains is consistency nitpicking.

## Findings, ranked by trust cost

| # | Finding | Screenshot | Kind |
|---|---|---|---|
| 1 | Drafts list sits on a pale slab that cuts draft text mid-word, overpaints the Suggestions edge, and at 440 px is wider than the window. It also floats mid-editor instead of under its button. | `used1/drafts.png`, `narrow1/drafts.png`, `dark2/drafts.png`, `fresh2/drafts_empty.png` | Unfinished |
| 2 | After Test, focus lands in the shortcut field; Escape then rebinds the global shortcut to Esc. | `last/settings.png`, `last/tested.png`, `last/delete.png` | Unfinished |
| 3 | Microphone and Provider lists are unstyled: they cover their own field, show a stray line at the bottom, and at narrow width bury two buttons. The ☰, Purpose and Versions menus are all styled. | `fresh2/micmenu.png`, `narrow1/mic.png`, `dark1/settings_provider.png` | Unfinished |
| 4 | Notices come in three builds and two places: amber at the top with ×, thin green at the bottom with nothing, tall green at the bottom with Undo. | `rec/cleanup_notset.png`, `used2/cleaned.png`, `used2/copyclear.png` | Unfinished |
| 5 | The same empty draft shows Clean up blue on first launch and grey after Copy & Clear. | `first/start.png` vs `used2/copyclear.png` | Unfinished |
| 6 | The "Copied… Undo" bar is gone within about 4 seconds. | `used2/copyclear.png` → `copyclear_later.png` | Taste, but costly |
| 7 | The draft title is cut mid-letter at half and narrow widths; the Purpose field beside it uses "…". | `sizes1/half.png`, `sizes1/narrow.png` | Unfinished |
| 8 | Leftover wording: the "LOCAL CPU" badge among state badges, "Bark" named once and never explained, "The note is kept in Drafts" where everything else says draft. | `rec/transcribing.png`, `first/t0.png`, `used2/copyclear.png` | Unfinished |
| 9 | Revert vanishes at half width and New at narrow width, with no hint. | `sizes1/half.png`, `sizes1/narrow.png` | Taste |
| 10 | The bottom bar has four button treatments: white, solid black, black outline, solid blue. Two solid "primary" buttons compete. | `rec/hovercopy.png` | Taste |
| 11 | The Suggestions button gets a thick black ring at narrow width; every other focus ring is thin blue. | `narrow1/sugg.png` | Unfinished |
| 12 | After pressing Stop, focus jumps to the Purpose field and the caret sits on the placeholder's "P". | `rec/transcribing.png` | Unfinished |
| 13 | The ⊗ in the shortcut field is a heavy blob (white in dark mode) among thin line icons. | `fresh2/settings.png`, `dark1/settings_provider.png` | Unfinished, small |
| 14 | With Suggestions hidden, the content centres in a column while the toolbar stays edge to edge. | `used2/copyclear.png`, `sizes1/large.png` | Taste |
| 15 | The ☰ menu opens rightwards, 160 px outside the window. | `fresh2/menu.png` | Taste |
| 16 | "Clean up done" lingers into the next recording. | `narrow1/recording.png` | Unfinished, small |
| 17 | Possibly my tool, low confidence: a suggestion's × stays boxed after the pointer leaves; Settings does not block the window behind it. | `used2/cleaning.png`, `last/large_drafts.png` | Unconfirmed |

## The three things that look best
1. **The status strip.** Warming up, standby, on air, transcribing and Clean up are one component in four colours, with the same badge, sentence, key hint and timer. The Clean up state says plainly that text is leaving the computer and to whom (`used2/cleaning.png`). This is the main reason the app feels trustworthy; keep every future state inside it.
2. **Light and dark are the same design.** Every screen I compared matched one for one, with no clipped or forgotten surface (`dark1/`, `dark2/`). The off-white and warm-grey palette with one orange and one blue is restrained and distinctive.
3. **The narrow layout and the pill.** At 440 px nothing overlaps: the mic field becomes an icon, Suggestions becomes a page with rewritten help, and the status text wraps (`narrow1/sugg.png`, `narrow1/cleaning.png`). The pill uses the window's own words and colour (`narrow2/pill_rec.png`, `pill_done.png`).

The versions menu also deserves a mention: "Version 2 (showing) · Clean up · 1:57 AM" needs no explanation (`used1/purposemenu.png`).

## The owner's three worries
- **Controls that don't look clickable: mostly fixed.** Buttons are clearly buttons in light mode. Three soft spots remain:
  - In dark mode, enabled and disabled buttons differ only by text brightness (`dark1/notset.png`).
  - The × on suggestions and on the amber notice has no outline until hovered.
  - The reverse problem is new: suggestion cards carry a blue accent bar and look clickable, but do nothing (`used2/sugg_click.png`).
- **Arrows: fixed in the window, not in the lists.** The three chevrons (mic, Purpose, Versions) are the same glyph and weight, and vertically centred. What remains is taste: the Purpose arrow is its own small square button, while the other two sit inside their control. The lists those arrows open are the problem (finding 3).
- **Too many dog logos: fixed.** I saw exactly one, the faint watermark in an empty draft, and it disappears once there is text. With the Windows title-bar icon that makes two, which is right.

## Runs and hesitations
Eleven runs, plus one refused because I wrote the command with shell variables instead of in full.

| Task | Runs |
|---|---|
| Fresh start, light (warm-up, ready, record, transcribe, Clean up not set up, menus, Settings) | 3 |
| Used state, light (drafts, versions, suggestions, Clean up, Revert, Copy & Clear) | 2 |
| Dark mode | 2 |
| Sizes | 3 |
| Settings Test, delete, large hidden | 1 |

- **Guessed wrong:** I clicked the Purpose arrow at its fresh-start position and got Versions, because the row re-lays itself (`used1/purposemenu.png`).
- **Expected something, got nothing:** clicking a suggestion card (`used2/sugg_click.png`).
- **Had to work out what happened:** Escape in Settings rebinding the shortcut (`last/delete.png`).
- **Hesitated:** whether "Bark" was a product, a model or a joke (`first/t0.png`).

## Not checked
- Import audio file, right-click menus, the New button's result (my shot of it was hidden behind the stuck Settings dialog), and actually completing a delete.
- Error states: no microphone, a failed Clean up, a failed Test.
- A recording reaching the 1:55 limit.
- Dark mode at large and half sizes, and the half-size fresh start. I saw dark at default and narrow only.
- Hover states beyond Copy all and the suggestion ×.
- The bottom 20 px of the window at 770 height, which falls off this 800 px screen.
