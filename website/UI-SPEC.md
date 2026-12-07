# UI spec: the IntentGrasp random-guess line, by test set

## Audience and job

A reader from Giuseppe Carenini's group, or any NLP reader, who knows multiple-choice benchmarks. In under a minute they should see the question the paper asked, what it reported, that we reproduced its random-guess line on the All Set, and that the same formula computed on the Gem Set gives a different line. Then they pick one of the 20 models from the paper's tables, see where it sits against each line, compare it with a second model and download the record.

## Visual direction from the research object

The research object is a multiple-choice answer sheet scored against a random guesser. The page borrows the optical answer sheet: cream paper, drop-out red printed rules and bubbles, pencil-grey ink for answers. Each model row in the application is a line of bubbles; a bubble is filled in pencil when the model's Gem Set average sits under that line. The chart is a single ruled strip, like the score scale printed on the sheet, with each computed line marked as a tick.

## Type pairing

- Charter (headings and running text): a book face that reads well at 250% and keeps the paper-report tone.
- Avenir Next (labels, controls, captions): a clear sans for the printed form fields.
- Menlo (figures in the chart and the model table): tabular digits so 15.18 and 16.87 line up.
- Weights 400 and 600 only. Sentence case everywhere, no tracked uppercase.

## Palette with contrast

Declared in palette.json and checked by `prt contrast`.

- Light: paper #f6f2e8, ink #1f1d1a (text), pencil #57514a (muted text), drop-out rose red #f91a5d (rules, bubbles, large figures; UI and large text only, 3.52 to 1), red ink #b0103f (red text at body size, 6.28 to 1).
- Dark: paper #1b1a17, ink #ece6d8, pencil #b8b0a1, drop-out rose red #f91a5d (4.42 to 1, UI and large text), red ink #ff8aa3 (7.8 to 1).
- The accent appears in three places: the printed rules, the Gem Set line on the chart and the bubble outlines. Nothing else is red.

## Spacing

A 4px grid. Steps 4, 8, 12, 16, 24, 32, 48, 64. Text column at most 68ch. Sections separated by 48 to 64, items inside a section by 8 to 16.

## Layout archetype

Answer sheet split. The first screen is two columns on wide screens: the paper's question, what it set out to do and its reported result, our reproduction of its line on the All Set, and the one action into the model check on the left; a saved example (GPT-5.4, a model under the paper's line by more than its run-to-run SD) on the right. The Gem Set line, the model counts under each line, the model nearest the line and the out-of-range All Set labels sit in the study section only, framed as a difference in which set the line is computed on. Below the first screen, a single column: the paper half, then our half, then the application, then disclosures. Everything stacks into one column at 40rem or at enlarged text.

## Signature visualisation

The bubble row: for a chosen model, two printed bubbles labelled with the two lines (the paper's 15.2 and the Gem Set line 16.87). A bubble is pencil-filled when the model's Gem Set average is under that line. A third mark, a hatched bubble, flags a margin smaller than the model's run-to-run SD. The measured chart is a horizontal ruled scale with the five computed lines (All Set 15.14 if out-of-range golds are unhittable, All Set 15.18, paper 15.2, simulated Gem 16.86, closed-form Gem 16.87).

## Control states

Native select elements for the two models, a button for export, and a button for the chart walk-through. Each has default, hover (surface step), focus (3px ink outline, 2px offset), active (pressed surface) and disabled states. Minimum target 44px.

## Motion

One user-started, finite walk-through on the chart: it steps through the five lines in order, one per 900 ms, with a Pause button; it stops when the tab is hidden and jumps straight to the end under reduced motion (the Play button is hidden then). No load animation.

## Copy tone

Plain report language. Every number carries its set and its denominator. The Gem Set line is described as a difference in which set the formula is computed on, never as an error. Headings name the setting they describe.

## References used and the decision each informed

1. Optical mark answer sheets (drop-out red printing on cream stock): the palette and the bubble signature.
2. The paper's own Figure 2 (models against one dashed random line): one chart, lines as ticks, no per-model bars.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent, no gradients or glows, sentence-case labels, tabular figures.
4. The /ui skill type and spacing scales: the 4px grid and the 1.25 type ratio.

## Accent change, 2 December 2026
The first accent, #ee3322, later failed the design registry check (CIEDE2000 7.7 from an earlier claimed accent; minimum 15). Replaced with #f91a5d, claimed with `prt registry-claim`. The red ink text colours moved to the same hue (#b0103f light, #ff8aa3 dark). All 16 declared pairs pass `prt contrast`.
