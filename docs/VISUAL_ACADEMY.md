# KEY QUEST 3.1 · Visual Academy

## Reference and scope
The supplied castle-route mockup is the visual reference: deep blue stone, warm lanterns, gold labels, locked arches and a large four-item bottom bar. The actual interface is composed of native Android controls and original resolution-independent Canvas artwork, not a clickable screenshot. This first pass is stylized vector art, not a photorealistic or fully painted reproduction. The light theme remains available for accessibility. No external images, requests or downloads are required at runtime.

## Shared art system
- CastleBackdrop: stone arch and side pillars, warm lanterns and starry background; applies to all screens.
- CastleSkin: beveled gradient surfaces, golden primary buttons, readable dark and light text.
- CastleGate: native accessible lesson control with decorative arch, unlocked/locked state, level number, three actual-progress stars and chest on the final unlocked level.
- CastleNavIcon: learning, map, practice and profile icons. The main four tabs share a fixed bottom navigation bar. Subpages retain the lesson flow/back/home controls.
- LessonIllustration: purpose-built educational drawings. Native captions and existing sound examples remain available.

## Illustration register for the first world

| Lesson | Step | Visual(s) |
|---|---|---|
| Preparation | Stable setup | X-stand, center position, feet on floor, relaxed vs raised shoulders |
| Preparation | Piano sound | TONE 001, SPLIT/LAYER off |
| Preparation | Pitch setup | Trans. 0 |
| Preparation | No pain | Shoulder comparison, MIDI message illustration |
| Posture | Chair height | Side view, forearm/wrist alignment |
| Posture | Wrist | Correct vs bent wrist, rounded fingers |
| Posture | Free movement | Relaxed vs raised shoulders |
| Posture | Self-check | Keyboard and MIDI events |
| Sound | Pitch | Frequency comparison |
| Sound | Volume | Amplitude comparison |
| Sound | Timbre | Different waveforms |
| Sound | Octave | C4/C5 keyboard diagram |
| Keys | Groups | Highlighted groups of two and three black keys |
| Keys | C | Highlighted C |
| Keys | F | Highlighted F |
| Keys | Semitone | E–F and B–C highlighted |
| Names | C D E | Keyboard with Russian and English names |
| Names | F G | Highlighted F G |
| Names | A B | Highlighted A B |
| Names | Sequence | Complete seven-note sequence |
| Keyboard | Orienting | C and F |
| Keyboard | Order | Seven white keys |
| Keyboard | C4 | 76-key range with actual C4 marker |
| Keyboard | Exact octave | C4/C5 comparison |
| Octaves | 12 semitones | Octave schematic |
| Octaves | MIDI numbers | C3/C4/C5 markers on full keyboard |
| Octaves | Registers | C3/C4/C5 markers |
| Octaves | Frequency | One vs double frequency |
| Fingering | Numbers | Right and left hands, 1–5 |
| Fingering | Right | Five numbered keys ascending |
| Fingering | Left | Five numbered keys descending |
| Fingering | Meaning | Finger number diagram |
| Ear | Compare | Ascending pitch diagram |
| Ear | Loudness | Amplitude diagram |
| Ear | Relative hearing | Descending pitch diagram |
| Ear | Sing back | Pitch comparison |
| First melody | Motif | Seven pitch markers |
| First melody | Parts | Two colored phrase sections |
| First melody | Pulse | 50 BPM timeline |
| First melody | Assessment | Note sequence |

47 scene instances across 40 guided blocks; some visual templates intentionally reused with specific annotations. These are schematic teaching illustrations. They do not claim to be anatomically exact or exact reproductions of the Casio control panel. Every diagram has a caption; multiple drawings in one step can be browsed with arrow controls.

## Progress semantics
One star: all guided steps completed; two: theoretical assessment passed; three: full lesson completed. For unconverted lessons a passed theory implies the first two stars. No change to XP, boss eligibility, assessment thresholds or established lesson IDs.

## Expansion standard
For every later guided block:
1. State one learning objective and explain it in simple language.
2. Choose a scene demonstrating the exact concept. Add separate scene variants for separate physical actions.
3. Include a short caption and explicit key rule, followed by a concrete activity.
4. Link a formative question and exam question to that taught rule.
5. Check diagrams against actual musical data, especially note names, octave, fingering, timing and accidentals.
6. Verify dark/light themes, text enlargement, TalkBack descriptions, small screens and actual hardware interaction.
7. Do not generate static labels on decorative assets; keep user-visible Russian labels as native text.

## Acceptance checklist
- All 4 top-level tabs are reachable, and navigation stays out of the way of active guided practice.
- Every lesson in world 1 opens its relevant illustrations. Multi-image controls do not block access to the explanation or force a long vertical wall.
- Visual states match stored progress, including revisiting completed lessons.
- Existing MIDI, studio, practice and backup paths are still reachable.
- Build, Lint, instrumentation compilation, then actual device/emulator screen checks.
- Review with a beginner before extending to remaining 110 lessons.
