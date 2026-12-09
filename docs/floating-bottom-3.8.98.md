# 3.8.98 — Floating bottom buttons and repertoire stability

Previous run 48317753668: 1462 OpenScore metadata rows successfully generated. Core and APK assembly passed; lint and Android test compilation passed; 60/61 instrumentation tests passed. Navigation failed with Android's "child already has a parent" exception. The short CI trace does not identify the exact callsite; the new library contained repeated card attachment and has been corrected.

Five separate bottom buttons (home, practice, MIDI, repertoire, profile), each with an individual background, transparent spacing and no common panel. The page uses full width, with scroll end padding to keep bottom content reachable. The full-screen performance screen remains without navigation. The decorative non-action logo is removed. IME hides floating menu on API 30+.

Added normalized index reuse, repeated-search regression and tempo selection (25, 50, 75, 100, 125, 150%). Playback, grading and score cursor use the same ratio. Source notes are not altered. Restart after completion begins at stage 1. MusicXML catalog is still an index, not 1462 validated playable scores. Existing signing rules unchanged. Version code 124; CI and physical MIDI pending.
