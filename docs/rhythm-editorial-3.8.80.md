# KeyQuest 3.8.80 — third world rhythm editorial review

## Scope
All ten rhythm lessons PULSE, LENGTH, HALVES, QUARTERS, SIXTEENTHS, RESTS, METER, ACCENTS, DOTS, COMPOUND (40 blocks). Rewrote explanations, recaps, practical actions and formative items; retained exam questions/answers, IDs, score data, progress and existing mandatory assessments.

- Pulse: distinguish steady beat, tempo and rhythm; BPM refers to a specified beat unit.
- Durations: distinguish written note value and seconds; count the entire beat before release.
- Halves: exact starts and releases, distinguish duration from number of attacks.
- Eighths/sixteenths: vocal subdivision and clapping before keyboard, keep one pulse.
- Rests: continue counting, release keys, disable sustain; whole-bar rest caveat.
- Meter: full bar vs note count, upper/lower numbers, explicit quarter units, grouping 3/4 versus 6/8 at equal eighth duration.
- Accents: metric weight vs force/time; existing practice does not score accents.
- Dots and ties: exact offbeat onset, distinguish duration dot and articulation dot, tied notes versus phrase/slur.
- Compound: distinguish eighth pulse from dotted-quarter pulse, triplet subdivision versus 6/8, syncopation demonstration and actual exam scope.

## Independent rhythm practice
40 manually authored one-key examples (four per topic). Score shown first; explanation, timeline and sample playback revealed on request. The sample uses the notation engine's sounding events at quarter=60 BPM, so rest offsets and ties are respected. It is not a metronome or graded MIDI task. Cards may recur, but not immediately. Some simple patterns intentionally recur in different topics with different questions. No changes to XP or unlock rules.

## Verification
Before commit, independently checked all 40 card durations, onset lists and tie merging using a separate script. Added JVM checks of all final 40 teaching blocks, stable IDs, every figure's completeness, and all 40 cards against independently specified timing. Previous practice-alignment checks remain. Export 10-third-world-editorial.tsv and 11-independent-rhythm-cards.tsv. New CI, actual audio and real-keyboard practice remain to be verified. Worlds 4–12, legacy banks and optional repertoire still need line-by-line review.
