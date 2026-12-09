# KeyQuest 3.8.78 — first world editorial review

## Scope
All ten first-world lessons (SETUP, POSTURE, SOUND, BLACK, LETTER, KEY, OCTAVE, FINGERS, EAR, FIRST), all four blocks each. Replaced 40 explanations, recaps, practical actions and formative questions; retained their IDs, all 40 existing exam questions and answers, the previously introduced applied scenarios, physical practice requirements and saved progress.

## Changes by lesson
1. Setup: stable stand, foot support, safe volume, one tone, automatic notes disabled, explicit transpose and MIDI limitations.
2. Posture: natural, movable position instead of rigid shape; avoid forcing a stretch; observation independent of MIDI.
3. Sound: listen first, then terminology; isolate pitch, loudness, timbre; velocity is not pressure; octave frequency comparison.
4. Black keys: distinguish full groups; irregularity at the keyboard edges; count transitions, not keys.
5. Letters: mixed-order recall both ways, B/H convention, no need to recite from C every time.
6. Keyboard: use landmarks to find all seven notes, then exact octave and MIDI; distinguish naming and finding.
7. Octaves: 12 intervals versus 13 inclusive keys; octave names and number changes, comparison on different notes.
8. Fingers: both hands use 1–5, mirrored position, flexible finger choice; no automatic finger verification.
9. Ear: distinguish demonstration from blind listening, avoid using volume as a pitch cue, optional singing in a comfortable register.
10. First motif: explicit right-hand fingering 1 2 3 4 / 5 4 1, targeted transition practice, explain pulse before duration, two bars of four beats, last note two beats. The lesson audio now derives onset and duration from the real scored motif at 50 BPM, instead of equal-length notes.

## Sources
Casio WK-240 user guide, EN-12–14 and EN-18: https://www.casio.com/content/dam/casio/global/support/manuals/electronic-musical-instruments/pdf/008-en/w/Web_WK240_CTK4400-ES1A_EN.pdf
WK-240 service manual key diagram (E1–G7): https://revenant1.net/casio/manuals/upd800k/wk240.pdf
Practice methods: https://music.stevensed.org/resources/effective-piano-practice/ (slow practice, small sections, metronome).
All descriptions are original paraphrases, not manual reproductions.

## Verification
Existing 3.8.77 CI passed. This update adds tests of the exact 40 runtime blocks, stable IDs, formative answers and first motif timing, and a 07-first-world-editorial.tsv export. It does not assert that physical posture, singing, acoustic sound, or all panel states have been objectively assessed. Device listening, physical play and independent teacher review remain necessary. Worlds 2–12 and optional banks still need line-by-line editorial review.
