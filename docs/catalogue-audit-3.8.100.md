# 3.8.100 — Catalogue audit

3.8.99 build and 61 Android tests passed; the three source downloads succeeded but all remained blocked: Crazy Jane (grace chord or tied grace), The Family Quarrel (one unrecognized part), Ah Love but a Day (overlapping same-pitch events).

New parser groups grace chords at one onset; supports an unidentified single pitched part with an explicit keyboard-arrangement warning; resolves same-key overlapping attacks by releasing at the next attack and extending the latter event to preserve the union of sounding time, with an explicit timing-adaptation warning. Tied grace, complex repeats, some ornamentation, and out-of-range pitches remain unsupported. Synthetic regression cases test all three changes.

CI attempts all catalogue downloads with eight workers, five-minute scheduling budget and 128 MiB total limit, reporting download failures and unchecked entries separately. The same runtime parser audits each downloaded file, producing full and grouped TSV reports. Only status metadata is packaged; scores are still downloaded on selection. A filter and individual compatibility labels are added. Parser success is not a guarantee of correct full notation or physical MIDI playback. Existing signing rules unchanged. Version code 126. CI pending.
