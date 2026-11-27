Everything got done, but Clean up's two suggestions had nothing to do with my prompt. I made 7 runs in total, and every run beyond the setup and dictation runs was exploration or a re-run of earlier steps.

## 1. Did it work?

| Job | Result | Runs |
|---|---|---|
| 1. Set up Clean up (Claude, key, model) | Done | 3 (the first run only looked, so the real route was found in runs 2–3) |
| 2. Dictate in one take, clean up as an AI-coding prompt | Done | 1 (re-doing setup each time was only because every run starts fresh) |
| 3. Look at the suggestions and decide | Done, but the suggestions were no use | 1 |
| 4. Copy, then start a fresh draft | Done | 1 |

**Where I hesitated or guessed**
- **Finding Settings (`start.png`).** There is no visible setup control. I clicked Clean up to see what would happen, and the amber banner with "Open Settings" appeared (`b/clean.png`). I only found Settings because of that banner. The ☰ menu also lists Settings (`b/menu.png`).
- **Provider choice (`c/settings.png`).** It defaulted to OpenRouter. I had to open the dropdown to find "Claude (Anthropic)" (`d/dd.png`). Once chosen, the address filled itself in and the Test button said "Connected · Key accepted · Model found" (`e/tested.png`). That was clear.
- **Settings overlap.** The Settings panel covers the left part of the window, including the Record and Clean up buttons. That was fine, but it looks a bit like a panel stuck on top.
- **Choosing a purpose (`f/purposes.png`).** I had to guess that the small ▾ next to the "Purpose" box opens a list. "Prompt for an AI agent" was in it, so I picked that.
- **Copy (`g/copied.png`).** Clicking "Copy all" gave no visible confirmation, such as a toast or a changed label. I only knew it worked because the `clipboard` step printed: "I want you to add a retry to the fetch function, with exponential backoff." A real user would have to paste somewhere to check.
- **Version label (`g/cleaned.png`).** The label next to Clean up changed to "Version 2 of 2". I guessed it meant the original and the cleaned text, but I couldn't tell for sure.
- **Suggestions (`g/cleaned.png`).** Both suggestions were irrelevant to a coding prompt, so I'd dismiss them: "Say when the decision was made" and "Name who checks the release notes". This is a stand-in model, so the problem may be the stand-in and not the product.

## 2. What worked well
- The setup banner offered "Open Settings" at the moment it was needed.
- The Test button gave a clear three-part success message.
- The recording state (ON AIR, timer, red Stop button) is unmistakable (`f/rec.png`). The dictated text appeared immediately.
- Clean up removed the filler words and showed a "Clean up done" banner (`g/cleaned.png`).
- New gave a clean, empty draft and reset the buttons (`g/fresh.png`).

## 3. Anything broken that I'm sure of
Nothing clearly broken.
- **Purpose box (`g/cleaned.png`, `g/fresh.png`).** The text reads "Prompt for ar" and is cut off. The clear (×) icon sits over the end of it. The full name can't be read once chosen. This is minor but visible.
- **New left the purpose set.** The purpose "Prompt for ar…" stayed after I started a fresh draft. That could be on purpose; I couldn't tell.

## 4. The one thing I'd change
Make the Settings route discoverable without having to fail first. For example, put a "Set up Clean up" hint in the Clean up area on first run, and show a "Copied" confirmation when Copy all or Copy & Clear is pressed.
