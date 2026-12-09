# KeyQuest 3.8.77 — Independent practice

## Previous build
Run 48250907116 reached the final curriculum checks. All 120 lesson scenarios and 960 active question structural checks passed; the build stopped because the audit wrongly assumed that every boss contains theory questions (KEYS is practice-only). The audit now checks declared theory requirements rather than forcing theory into every boss, exports one overview row for each of the 36 challenges, and preserves their real gameplay requirements.

## Added
120 independently authored, skill-specific practice tasks and 120 corresponding observations (one per lesson). Accessible on the guided recap and guided practice screens. Criteria can be revealed after trying; the task is optional and does not change the required test, mastery, stars, XP, unlock rules, MIDI evidence or save format.
Focus: apply a skill to an example without copying the explanation, then compare the result, isolate the difficulty, and retry. Includes practical keyboard tasks, notation reading, rhythm, hand coordination, theory application, blind ear practice, self-assessed expressive work, safe model-specific Casio procedures, creative exercises and concert preparation. No claim that all physical skills can be measured by MIDI.

## Audit files
01-learning-blocks.tsv, 02-all-question-banks.tsv, 03-boss-question-inventory.tsv, 04-legacy-issues.tsv, 05-independent-practice.tsv, 06-boss-overview.tsv. Built from the production curriculum after overlays, not from stale source drafts.
Automated checks enforce complete skill coverage, distinct nonempty goals and criteria, and existing exam regressions.

## Limits
A second pedagogical/editorial review of the actual final text and legacy exercises is still needed. The new practice is not a recorded or graded task. Device playback, MIDI timing and real WK-240 operation are not established by JVM checks. Optional exercises and repertoire need separate review.
