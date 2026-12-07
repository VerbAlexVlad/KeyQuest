# KEY QUEST 3.2 Preview 1 — Замок и наставник

## Design goals

Continue the user-approved castle art direction from 3.1, with more depth and distinct decorative scenes. Keep all labels and tap targets as native Android views; do not make a screenshot into an interface. The assets are original procedural illustrations, not imported copyrighted game art or a pixel-identical reproduction of the supplied reference.

## Included assets

- PaintedHall: deterministic stone masonry, arch crown, moonlit windows, floor perspective, gold-framed banners, lanterns and ivy. Four dark background variants use room-specific color accents. Light mode remains intentionally quieter.
- RoomPortrait: four interior panoramas (learning hall, stair/chest hall, practice studio, treasure chamber). Learning, practice and profile use the corresponding header art. The map uses the detailed individual gates instead of a large additional banner.
- PaintedGate: ten motifs for the ten positions of a world, with different lock, active and star states. The first world's motifs follow its ten lesson topics. In subsequent worlds these are reused as decorative motifs, not precise educational diagrams.
- StairConnector: compact winding staircase connectors between rows.
- CatMentor: black/slate cat in a burgundy cloak and a gold music medallion. Three expressions and native contextual captions. No modal overlays, timer or XP effect.
- Existing CastleSkin, CastleNavIcon, LessonIllustration and the 47 scene instances from 3.1 are retained.

## Behaviour
- The world route displays actual earned stars out of 30, using existing guided progress and academy mastery.
- Only the next unfinished accessible lesson has a strong golden halo. Other unlocked and locked gates keep their existing navigation behaviour.
- Guide appears on the home screen, guided lesson introduction, guided answer feedback and summary. Correct and incorrect answers update its expression. Text remains visible and informative even without the art.
- Dark primary button gradient bottom lightened for legibility.
- No changes to course eligibility, assessment thresholds, MIDI or user data schema.

## Validation
The prior 3.1 build completed compilation, APK signing, lint and Android test compilation. 3.2 adds two instrumentation tests for deterministic drawing, distinct gate/room/cat images, state changes and backdrop opacity. Actual runtime execution on Android and user testing on Galaxy S23 remain necessary.

## Next
Review screen screenshots and first-world study flow. Expand the educational interaction layer (live keyboard, correct finger-motion cues and time-dependent diagrams) before extending to remaining 110 lessons. The current art is stylized, shaded, procedural 2D; it does not yet match the full painterly detail of the reference. Decorative motifs are not substitutes for technically accurate instruction.

## Test build signing
The private GitHub Actions cache attempts to reuse a debug keystore across previews. This is not a permanent production signing strategy; cache eviction or key mismatch can prevent an in-place update. Check the certificate fingerprint and make a backup before uninstalling any existing app.
