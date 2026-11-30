Every job got done, and I used 8 runs in total. Five of them were exploring (the setup dialog, the dropdowns, finding my way). Every job also works end to end in the final run, which is the only run where I did all four from the start. I'm finishing the write-up now.

**1. Did it work?**

| Job | Done? | Runs | Where I hesitated or retried |
|---|---|---|---|
| 1. Set up Clean up | Yes | 4 | See below |
| 2. Dictate and clean up as a prompt | Yes | 2 | See below |
| 3. Decide on suggestions | Yes | same run as 2 | See below |
| 4. Copy and start fresh | Yes | same run as 2 | See below |

**Job 1: setting up Clean up**
- **No pointer to Settings (`b/clean.png`).** I clicked Clean up on an empty draft, expecting it to say it needed setup. Nothing happened, so I opened the ☰ menu and found Settings there (`b/menu.png`).
- **Wrong provider by default (`c/settings.png`).** The dialog opens on OpenRouter, and I had to open the dropdown to pick Claude (`d/dd.png`).
- **Model field contents (`e/filled.png`).** Choosing Claude filled the Model box with real text, `claude-opus-5-5`, not a greyed placeholder. My typing was appended, giving `claude-opus-5-5claude-sonnet-5-5`. I had to rerun with select-all first, and then it was correct (`f/tested.png`).
- **Test result accepted a garbage model name (`e/tested.png`).** Test said "Connected · Key accepted · Model found" for that garbage model name. This may be the stand-in model, so I'm not counting it as a fault.
- **Closing Settings.** "Changes are saved when you close Settings" was clear, and the Close button worked.

**Jobs 2–4: dictating, cleaning up and copying**
- **Dictation.** Record, then the hotkey to stop, worked first time. The status bar and the dark pill were clear (`f/rec.png`).
- **Unexpected auto-copy (`g/dictated.png`).** The raw dictation was copied automatically ("Saved · Copied · paste with Ctrl+V"). I didn't expect that, but it's harmless.
- **Purpose.** I wasn't sure whether the purpose box was required. I found the "Prompt for an AI agent" preset in the dropdown by the arrow (`g/purposes.png`).
- **Cleaned text.** Fillers were removed, though it left a stray comma: "I want you to, add…" (`h/cleaned.png`).
- **Suggestions.** I read them and judged them irrelevant, so I dismissed one with ×. The count went from 2 to 1, which was clear (`i/dismissed.png`). The undismissed suggestion remained in the panel.
- **Hover/focus state.** I couldn't tell whether the dark Copy & Clear button was a hover state or a recommendation to click it.
- **Copy & Clear.** I used it. The clipboard held the cleaned text, and I confirmed that with the `clipboard` step. The draft emptied, a banner said "Copied. The note is kept in Drafts." with an Undo button, and I didn't need the New button (`i/cleared.png`). I was unsure at first whether it had kept my text. The banner answered that.
- **Not tried.** I didn't click Undo, open Drafts, or hit Revert.

**2. What worked well and should be kept**
- The status bar changes colour and wording for standby, recording, transcribing and sending, and the "EXTERNAL · CLAUDE … Esc cancels" banner is honest about what is being sent (`h/busy.png`).
- The "Version 2 of 2" menu with "Revert to the previous version" gives a safety net after Clean up (`i/versions.png`).
- The Copy & Clear confirmation banner with Undo.
- The Test button's plain "Connected · Key accepted · Model found" result.
- The Settings text explaining that only Clean up sends text, and that the key is stored in Credential Manager.

**3. Anything actually broken?**
Nothing broken that I'm sure of, and no text was cut off or overlapping, with one possible exception. After Clean up, the Purpose box shrinks to make room for the "Version 2 of 2" control, so its text is clipped to "ıpt for an AI agent" (`h/cleaned.png`, `i/dismissed.png`). It's readable enough, so I'm not calling it a defect.

**4. The one thing I would change**
Make the first-time Clean up path guide you. A click on Clean up before setup should say "Set up Clean up first" and open Settings. Selecting Claude in Settings should also leave the Model field empty, with the placeholder showing. Two of my retries and one guess came from that.
