# 3.8.103 — Grace ties and disclosed tie fallback

3.8.102 compiled and catalogue audit completed: 966/1462 parse (177 direct, 789 adapted), 448 blocked and 48 HTTP 404. Android instrumentation did not run: emulator boot timeout. No verified APK from 3.8.102.

Schedule grace notes before merging sounding ties, allowing a grace to hold into a same-pitch principal note. Exact chronological ties remain merged with staff/voice preference. Missing/ambiguous endpoints preserve separate written attacks and durations, with explicit practice adaptation warnings; dangling starts are not extended. This is not a reconstruction of intended phrasing. Other unsupported grace timing and ornaments remain blocked. Six regression cases added. No Android test gate weakened; a fresh normal CI run is required. Version code 129, signing unchanged.

Remaining 404 entries require separate investigation of upstream paths. New catalogue counts and physical MIDI behavior are not yet verified.
