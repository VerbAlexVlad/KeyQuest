# KeyQuest 3.8.90 — integrated curriculum audit, pass 1

Baseline: actual final data from successful core test export of 3.8.89 (run 48296184464, course-audit artifact 16280751967). Not a claim that every optional item has received a human semantic review.

- 120 lessons, 480 blocks, 960 active questions, 1,874 legacy/optional questions.
- 2,834 total entries have no structural issue in the baseline inventory (nonempty text, distinct options, unique correct answer).
- 134 prerequisite edges, no forward or missing prerequisite.
- 68 lessons declare required practice; the remaining lessons are theory/self-check, not falsely described as MIDI-scored.
- 36 boss definitions, 388 theory-question placements, no theory skill outside the declared prerequisite closure.
- One identical prompt within the same lesson (SIXTEENTHS step 1), plus near-verbatim pairs and feedback gaps. Repeated prompts across different lessons can be purposeful spaced retrieval.
- First-world final guardian has only SETUP, LETTER and KEY in its declared requirement closure; the other 7 skills are not directly required by that boss. The route places the guardian after all ten lessons. Actual world unlocking and bypass behavior need further source/UI verification; do not infer a progression bug from boss requirements alone.

Corrections in 8 prior editorial/transfer source files (22 targeted row edits):
- Different formative questions in BLACK, LETTER, FIRST, STAFF_LINES, SIXTEENTHS, DOTS, COMPOUND, MIRROR, BASS_MELODY; stable IDs; existing mandatory checks kept.
- Clarified answer-supporting recap in EAR, SIXTEENTHS, BASS_MELODY, INDEPENDENT_RHYTHM, DUET, MINOR, FIFTHS, MAJOR_CHORD, SEVENTH, EAR_RHYTHM and EAR_INNER.
- FIFTHS explanation includes direction on conventional sharp side of circle; EAR_RHYTHM applied question explicitly states order of sounds rather than only quantities.
- No changes to MIDI thresholds, unlock conditions, save format, scores or question IDs.

New integrated JVM audit: graph acyclicity and prerequisite ordering, question ID separation, structural validity of both banks, distinct prompts within each active lesson, exam selection and preserved question content across 16 random seeds for all 120 lessons and 36 bosses, requirement closure coverage, explicit regressions for the corrections. TSV exports 31-prerequisite-graph and 32-boss-requirement-coverage. Original audits retained.

Remaining: semantic review of every legacy/optional question, all active question pairs not yet individually reviewed against explanations, actual unlock/review route and practice generators, library repertoire and full physical-device testing. Build not verified for this new commit.
