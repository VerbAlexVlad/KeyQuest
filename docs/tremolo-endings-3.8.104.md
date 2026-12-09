# 3.8.104 — Measured tremolo and alternative endings

3.8.103 passed CI: 1110/1462 entries parse (177 direct, 933 adapted), 304 blocked, 48 HTTP 404. Three initial regression files parse.

Single-note measured tremolo subdivides the written duration by the number of strokes. Two-note and unmeasured tremolo remain unsupported; irregular durations are rejected. Only clearly paired first/second endings with standard left/right markers and a two-pass backward repeat are expanded; nested and nonstandard endings remain blocked. Synthetic regression cases cover both features.

Upstream path verification attempts to resolve missing catalogue paths against the complete OpenScore Git tree. Only a unique identical lc score filename under the same composer directory is accepted; no fuzzy title match. Changes and unresolved paths are logged. Existing working paths are unchanged. Repaired URLs may create new local practice-progress keys (the old key uses URL). Network failure keeps original metadata. CI and device playback pending. Version code 130, signing unchanged.
