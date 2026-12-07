# Unslop review

Checklist: the unslop signs list by Damir Sokolovsky, CC BY 4.0, commit 620163e (credited in THIRD_PARTY_NOTICES.md).

## Screens looked at

3 images opened: `qa/screenshots/desktop-home.png` from the first QA run, `qa/screenshots/phone-text-250.png` from the second run (too tall to read at full scale, so the overflow was traced with a script instead), and one crop joining the tops of `tablet-text-200.png` and `phone-text-250.png` from the final run.

## Direction

- Product: a check of one benchmark baseline, for NLP readers who want to see which test set a random-guess line belongs to.
- Character: exact, printed, quiet.
- World: an optical answer sheet, with cream stock, drop-out red rules and pencil marks.
- Moments: the ruled chart of five lines and the bubble rows in the model check.
- Signature: answer bubbles, pencil-filled when a model sits under a line, hatched when the gap is inside the run-to-run SD.

## Signs found and fixed

- Mixed number formats: the chart printed the paper's line as 15.20 while the prose says 15.2. The chart label now prints 15.2.
- Hyphenation in the saved-example card broke words like "computes" across lines in a narrow column. Hyphenation is off in that card.
- Uneven rhythm: the gap under the first screen was larger than the gap between later sections. The bottom padding of the first screen went from 32 to 16.
- The headline overflowed the phone width at 250% text because one word ("IntentGrasp's") was wider than the screen. The heading size is capped at 10vw and long words may break.

## Signs checked and not present

No gradients, glows, blobs or glass cards. No emoji or icons. No tracked uppercase labels; all labels are sentence case. Headings at weight 600, body at 400. One accent (drop-out red) on rules, bubble outlines and the Gem Set marks only. One chart with three mark styles and muted ticks. No pill badges beyond the quiet evidence labels, no hype words, no exclamation marks. One primary action on the first screen. Motion is one user-started walk-through on the chart with an opacity change only.

## Remaining

The evidence labels use a thin bordered box. They read as quiet text at 200% and 250%, so they stay.

## First-screen rework, 2026-12-02

The first screen now leads with the paper's question, what it set out to do, the All Set reproduction (15.18%, n = 12,909) and the one action into the model check. The saved example is GPT-5.4, a model under the paper's line by more than its run-to-run SD, filled from data.json. The Gem Set line, the model counts, the model nearest the line and the out-of-range All Set labels moved to the study section.

QA rerun: 39 of 39 pass. Opened 3 images: desktop-home.png, tablet-text-200.png, phone-text-250.png. No new signs: one accent, one action on the first screen, no badges or icons added, the example card keeps the same card style as before. At 200% the example card stacks under the opening text and reads cleanly.
