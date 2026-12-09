# 3.8.106 — Range adaptation and paired tremolo

3.8.105 failed at core:compileKotlin: the project Result shadows kotlin.Result. Qualify kotlin.Result.success. The previous tested APK is 3.8.104 (1139/1462 entries parse; 283 blocked, 40 HTTP 404). No verified 3.8.105 APK.

Retain the existing whole-score octave fitting first. When that fails, try constant octave offsets for each of the two written staves, minimizing the difference between offsets, then total movement. Reject any mapping that causes overlapping independent notes to share a key. The pitch classes, each staff's internal intervals, and timing remain intact, but intervals between staves may change. The adaptation is disclosed in the existing warnings. Staves are not assumed to be hands. Overwide single-staff scores or scores without a collision-free mapping remain blocked.

Support contiguous, equally timed two-note measured tremolo pairs in one staff and voice, with matched strokes and note type. Expand alternating notes using the two actual XML durations; reject orphan endpoints, ambiguous/chord pairs, inconsistent durations and free tremolo. Source: https://www.w3.org/2021/06/musicxml40/musicxml-reference/elements/tremolo/. Twelve core checks added. CI, catalogue counts and physical MIDI verification pending. Version code 132. Signing unchanged.
