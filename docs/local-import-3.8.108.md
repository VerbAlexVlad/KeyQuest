# 3.8.108 — Local repertoire import

3.8.107 passed CI. Catalogue 1391/1462 with available part, unchanged.

Android document picker selects a file, copies at most 8 MiB, validates it before storage, deduplicates by SHA-256, stores in private app files with local metadata. Maximum 100 imports / 64 MiB total. Local entries participate in library search and available-only filter; play and study work without network. Delete removes local copy, not original. Existing remote statistics stay separate. Imports are not included in profile backup yet and may be lost on uninstall. No external storage permission required.

MIDI SMF format 0/1 PPQ supports running status, note on/off, chords, tempo changes and separate track/channel choice. Percussion, SMPTE timing, format 2, malformed notes and unsupported ranges rejected. MIDI notation is approximate; velocity, controllers, sustain, pitch bend and original instruments are not reproduced. MXL/MusicXML use existing parser. Seven JVM checks and one Android persistence/deduplication test added. File picker flow and actual device playback not yet verified. CI pending. Version code 134, signing unchanged.
