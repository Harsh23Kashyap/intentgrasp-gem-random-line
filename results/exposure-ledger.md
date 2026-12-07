# Exposure ledger

What of the evaluation cohort (Gem Set test file, 470 instances) was seen before the seal.

| Date | Stage | What was seen | Effect on the design |
|---|---|---|---|
| 2026-12-02 | Reading | Table 5 Gem Set means (7.14 options, 1.01 correct answers) and Tables 8 and 9 Gem Set model scores, from the paper | The hypothesis direction was formed from these published numbers |
| 2026-12-02 | Reading | Authored diagnostic: the Appendix A.3 closed form on the Gem Set file, 16.87% (n = 470), with option and answer counts | The hypothesis and the Claude-Opus-4.7 comparison were formed after seeing this value. The sealed run is therefore a confirmatory recomputation through a second code path (the released scorer), not a blind test |
| 2026-12-02 | Baseline | The first Gem Set record (field names) and the file's sha256; no score computed. The baseline and the discriminating-power check used the All Set only | None |
