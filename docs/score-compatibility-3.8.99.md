# 3.8.99 — MusicXML compatibility

3.8.98 passed CI. Device feedback: Crazy Jane, Ah Love but a Day, The Family Quarrel fail at loading. Source URLs resolved from the OpenScore catalogue; binary access was unavailable in the authoring environment. CI downloads these exact three MXL files and reports parser success or blocker in 37-repertoire-real-files.tsv. The report does not imply actual MIDI execution.

Shared parser now recognizes keyboard metadata, General MIDI keyboard programs and grand staff; resolves chronological ties across staff/voice with ambiguity rejection; handles ordinary chromatic transpose and following-note grace timing, with disclosed default duration when not specified. Simultaneous unisons use one physical key. Complex repeat, ornament, grace and overlapping same-pitch cases can still be rejected. No substitution of unrelated music. Existing simplified score renderer is not full engraving. Bottom nav system inset correction. Version 125. CI pending.
