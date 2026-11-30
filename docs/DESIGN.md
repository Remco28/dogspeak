# Design decisions

Choices of taste for Dogspeak's windows, so they are made once. Shared palette,
timing and layout values live in `dogspeak_app/ui_values.py`; Qt-specific sizes
and stylesheet rules live in `dogspeak_app/qt_design.py`.

## Both platforms

- **Theme: Field Recorder + ON AIR.** Inspired by tactile pocket voice hardware
  (Braun / Dieter Rams / field recorders) paired with broadcast **ON AIR**
  transparency. Warm matte paper (`#F3F1EB`) in light mode, matte anodized
  graphite (`#191917`) in dark mode, crisp 1px hairlines, minimal radii (4–6 px),
  and signal orange (`#E8551E` / `#F0622A`) for the ON AIR lamp and active
  recording state. Follows the OS light/dark appearance automatically.
- **Layout: Focused Instrument (single-prompt workbench).**
  1. **Slim header:** puppy-behind-the-microphone mark, Dogspeak wordmark,
     inline draft title, compact New/Open draft controls (drafts are secondary),
     microphone selector, Suggestions toggle and `☰` menu.
  2. **Eye-level Hero Instrument Strip** directly above the editor (replacing
     the buried bottom status bar): monospace state lamp (`WARMING UP`,
     `STANDBY`, `● ON AIR`, `LOCAL CPU`, `↗ EXTERNAL · <provider>`, `ERROR`),
     plain-language status, tabular timer, and a ruled progress bar during
     loading, recording, transcription and Clean up.
  3. **Draft sheet:** generous centered/breathing numbered-line editor; locks
     clearly when an external LLM is rewriting.
  4. **Bottom Instrument Dock:** the three core actions in workflow order —
     **Record / Stop** · **Purpose + Clean up (+ Revert / Versions)** ·
     **Copy & Clear (+ Copy)** — wrapping gracefully so the window stays fully
     usable down to `440 px` wide (snapped beside a terminal or IDE).
- **Puppy-behind-the-microphone mark:** anchors the top-left header and appears
  quietly in the Hero Strip during wait states (model startup and external LLM
  rewrites) without paw-print decoration or gimmickry.
- **Recording cap transparency:** live capture auto-stops at 115 s (5 s below
  the engine's 120 s limit). Recording displays `M:SS / 1:55` with a ruled fill
  bar that shifts to warning amber in the final 20 s (`>= 95 s`). The floating
  pill also displays `M:SS / 1:55` and its progress bar.
- **Copy & Clear** is a primary dock action (`Ctrl+Shift+X`). Copy All remains
  available independently (`Ctrl+Shift+C`). Clear is a secondary menu action.
  "Clear" empties the editor and retains the draft title, saved transcripts and
  versions; "Delete draft" removes the saved draft and its transcripts.
- Copy & Clear reads the clipboard back before clearing. Any intervening edit,
  draft switch or active recording/transcription/Clean up prevents the clear.
  Clearing is one native undo step, with a brief message and Undo button. That
  button disappears after another edit or draft switch; `Ctrl+Z` still follows
  normal editor history. No confirmation dialog is needed for an undoable clear.
- **The pill** looks the same on both systems: dark graphite, rounded, a
  coloured dot per state (signal orange recording, amber transcribing, green
  saved, orange error, grey for information), bold title with `M:SS / 1:55`
  while recording, dimmer hint, and a bottom progress bar during recording.
- **Motion:** instant. No animations.
- **Words:** "draft" (never document or note), "Clean up" (two words, as a verb
  and on the button), "suggestions", "version", "purpose", "microphone".

## GNOME (GTK4 / libadwaita)

Apply the Field Recorder + ON AIR CSS theme via `Gtk.CssProvider`, switching
automatically with `Adw.StyleManager`'s `notify::dark`. Keep native GTK
accessibility, `GtkSource.View` line numbers and native `Adw.ToastOverlay`
feedback. Global shortcut: `Super+R`.

## Windows (Qt / PySide6)

Apply the Field Recorder + ON AIR palette and stylesheet via
`qt_design.stylesheet(dark=...)`, following the Windows light/dark system
palette automatically. Feedback such as "Copied and cleared" appears in a
notice bar above the bottom Instrument Dock, with its Undo button, for
`ui_values.FEEDBACK_SECONDS`. Global shortcut: `Ctrl+Alt+R`, changeable in
Settings (`Win+R` is reserved by Windows).

Frank's notes on 0.4.0 (2026-11-27), applied to the Windows window only for now:

- **No logo or wordmark in the header.** Windows already shows the dog and
  "Dogspeak" in the title bar, so the header starts with the draft title. The
  dog appears once more, faintly (`WATERMARK_OPACITY`), in the middle of an
  empty draft, and goes as soon as there is text. It no longer appears in the
  status strip.
- **Everything clickable has a border.** New, Drafts and Suggestions are
  ordinary buttons. Suggestions stays pressed in (accent tint) while the panel
  is open. Flat buttons are kept only inside the Suggestions panel.
- **One drawn chevron** (`qt_controls.paint_chevron`) on every list and every
  button that opens a menu, centred vertically, in the text colour. Qt's own
  stylesheet arrows are switched off because they sat in a box or in the
  bottom corner.
- **The microphone list shows a microphone glyph** instead of a "Mic" label.
- **A window too narrow for the draft and the Suggestions panel side by side**
  hides the panel. The Suggestions button then swaps the panel with the draft,
  without changing the saved choice.

After round 1 of the design review (2026-11-27), Windows window only; Frank's
choices are marked (Frank):

- **Copy & Clear starts a new draft** (Frank). It copies, checks the clipboard,
  keeps the note in Drafts as it is, and opens a fresh untitled draft. The
  notice's Undo goes back to the note and removes the fresh draft if it is
  still empty. The menu's plain **Clear** still empties the draft in place.
  GTK still empties in place; bring it in line when the Linux window gets
  this revision.
- **Dictating into another app also adds the text to the draft** (Frank), and
  the pill says so: "Copied · paste with Ctrl+V · also in the draft".
- **The pill shows only while Dogspeak is not the window in front** (Frank);
  in front, the status strip says the same thing.
- **Transcribing is amber** in the strip and the pill (Frank); green stays for
  "saved".
- **Tab leaves the draft** for the next control; Ctrl+Tab types a tab (Frank).
- **Half a laptop screen keeps the draft and a narrower Suggestions panel**
  (`PANEL_NARROW`, Frank). Below that the panel swaps with the draft.
- A new draft's title field is empty with "Untitled" as its hint, so typing
  a title replaces nothing. Enter in the title goes to the draft.
- Undo and Redo are in the ☰ menu with their shortcuts.
- The dock uses two rows below a stage width of `DOCK_ONE_ROW`; below
  `DOCK_COMPACT` Revert moves into the versions menu, which always offers
  "Revert to the previous version". The revert button says "Revert".
- The status strip keeps the meter's space when idle, so it never changes
  height; Record and Stop are the same width. Idle it reads "Up to 1:55 per take".
- Suggestions are notes with an accent rule on the left, not white cards, so
  they do not look like buttons; only their ✕ acts.
- The setup banner and the Copied notice are inset, rounded, outlined cards
  aligned with the status strip and the dock.
- Every button shows keyboard focus with an accent border.
- An empty draft greys out Copy all and Clean up as well as Copy & Clear.
- Settings says "Changes are saved when you close Settings." beside Close.

After round 2 of the design review (2026-11-27):

- **The dock always uses two rows**: Record, Copy & Clear, Copy all; then the
  purpose, Clean up, Revert and versions. One row never fit within the dock's
  maximum width, and Record kept changing rank between layouts.
- The status strip has equal padding above and below; its progress bar is
  drawn inside the bottom padding, so the strip never changes height.
- With Dogspeak in front, "No speech detected" and "Recording cancelled" show
  in the notice bar (there is no pill then). A finished Clean up says its
  suggestions replace the earlier ones.
- "Ready · Ctrl+Alt+R" in the status strip is a link to Settings, at the
  shortcut. The shortcut field says how to change it.
- The microphone list ends a long name in "…" and names the full choice in
  its tooltip. Below 600 px it shows only its glyph, and New moves into ☰,
  so Drafts can stay in the top bar.
- Undo and Redo in ☰ follow the draft's history and are off while Clean up
  has the draft locked.
- Tab follows the window top to bottom: header, draft, dock, panel.
- Filled and pressed-in buttons show focus with a 2 px border.
- A model Settings suggests is selected when you click into it, so typing
  replaces it. The Model hint no longer names a provider's model.
- The setup banner can be dismissed with ✕. Banner and notice are centred
  like the strip and dock, at most as wide.

After round 3 of the design review (2026-11-27):

- **One rule for the keyboard**: when the control that has it greys out or
  hides, the keyboard goes to the draft (or to the Suggestions button when the
  panel has replaced the draft), never to the next control in line.
- Escape in the shortcut field leaves Settings, as everywhere else; it is never
  captured as the shortcut. Test no longer greys out while testing.
- Alt+Up and Alt+Down move lines only in the draft; elsewhere they open lists.
- Revert and the versions button are always in the dock, greyed until a
  Clean up, so nothing moves when the first version appears.
- Suggestions are plain rows with a hairline between them; only ✕ acts (Frank).
  The purpose box and its menu stay as they are (Frank).
- "Clean up done" appears only when a Clean up made a version; a cancelled one
  says nothing. Notices clear when the next take or Clean up starts.
- Starting a take with the panel in place of the draft brings the draft back.
- The ☰ menu opens leftwards, into the window.
- Words: "ON THIS PC" while transcribing; "the speech model", not "Bark";
  "This draft is kept in Drafts", shown for 10 s.

After round 4 of the design review (2026-11-27):

- The title box shows a pencil when it is not being edited, and the first click
  selects the whole title, so typing renames the draft.
- Dismissing a suggestion leaves the keyboard in the draft.
- Empty drafts list last in Drafts; the Drafts box is never wider than the window.
- Any notice goes when the next take starts, the "Copied" one with Undo too.
- Copy all confirms with "Copied. Paste it with Ctrl+V."
- With a provider chosen but no key, Clean up asks for the key, even on an empty draft.
- The versions button keeps one width ("No versions" up to "Version 20 of 20"),
  so the purpose arrow never moves; "Clean up done" compares the newest version,
  so it shows at the 20-version limit too.
- Tooltips are dark ink on paper, in both themes; drop-down rows are padded like
  menu rows; greyed buttons lose their fill, so they read as off in dark mode too.
- Escape, with or without other keys, is never captured as the shortcut;
  Backspace and Delete clear the field.
- Hiding Suggestions always gives the keyboard to the draft. The title's pencil
  shows only when the box has room for it; drop-down lists use a plain list view
  so their rows take the menu padding.

After the review, Frank's calls (2026-11-28):

- Drafts is a drop-down list under its button (with a chevron), not a dialog.
  It closes on a pick, Escape, or a click away; Ctrl+O opens it with the
  keyboard in the list. The open draft is marked "Open".
- Delete asks inside its row ("Delete this draft for good?" with Keep and a red
  Delete), because a separate box would close the list. The Delete key asks for
  the selected row; Escape backs out of the question before closing the list.
- No side-by-side compare of versions: not needed.
- Settings keeps opening on OpenRouter, the provider most people will use.
- **Copy & Clear depends on the title** (Frank, replacing the rule above). A
  titled draft is a working document: it stays in Drafts and a fresh untitled
  draft opens ("Copied. “Title” stays in Drafts."; Undo goes back to it). An
  untitled draft is a throwaway, such as a prompt: it is deleted with its
  transcripts and versions, and a fresh draft opens ("Copied and cleared.";
  Undo puts the text back in a new untitled draft, without its versions).
- **Blank drafts never pile up.** An empty, untitled draft is deleted when you
  leave it, and at start-up; New on a blank draft keeps it.
- **☰ → Delete this draft…** deletes the open draft after a warning box; the
  Drafts list keeps its per-row Delete.

Microphones (2026-11-30):

- The microphone list follows plugging and unplugging, on both windows. Windows
  announces device changes to the window (WM_DEVICECHANGE); PortAudio then
  rescans, but never while a take is recording, since restarting it closes every
  stream. Coming back to the window also re-lists, if 10 s have passed. On Linux,
  `pw-dump --monitor` reports PipeWire changes.
- An unplugged microphone stays chosen: the list shows System default and
  recording falls back to it, and the microphone is picked again when it comes
  back. Only a pick by the person is saved.
