# 3.8.101 — Library preview

3.8.100 passed CI, 607/1462 catalogue entries parse (118 without detected adaptations, 489 adapted, 807 blocked, 48 unchecked). All three user-reported regression files now parse with warnings.

Each library result is a weighted text column and two 48dp icon buttons stacked at right: note opens training; play loads and plays the keyboard arrangement at source tempo without MIDI or orientation changes. Play becomes stop during loading/playback. A single view-owned player cancels old callbacks and releases sounding notes on stop, search/filter, page change, detach or hidden window. Blocked entries retain disabled buttons. Sound is rendered by the existing piano engine, not a recording or full vocal/orchestral arrangement. New navigation checks inspect the two controls.

Ordinary non-nested repeat barlines (explicit or implicit start, bounded repeat count) expand measure order and restore divisions/transposition/tempo on jump. Alternative endings, nested repeats, ornaments and range problems remain separate blockers. Re-run the catalogue audit for real results. Version code 127; CI and physical-device audio pending. Signing unchanged.
