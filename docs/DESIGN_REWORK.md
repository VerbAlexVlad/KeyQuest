# KeyQuest: visual redesign baseline (3.8.63)

Source: user's KeyQuest_Design_TZ.zip, Техническое_задание.md (16 sections), selected variant 07 of second collection. Reference is not production art.

## Audit

- MainActivity.worldDetail still builds two cards per row; RouteStairs creates nine separate connectors. WorldAtmosphere and scenic banner are separate from the cards. WorldPortalView draws individual gates. BossPortrait items are below the route. None of these is a continuous world scene.
- Existing 10 lesson identifiers per world, 12 world arrows, QuestAppearance totals, Academy eligibility/completion, GuidedResume positions, star milestones and Game.eligible/won must remain the source of truth. Three stars currently mean completed guided steps/theory/full credit; they are not proof of 100% performance. Do not silently change this meaning.
- Current bottom bar is native, fixed, with CastleNavIcon and accessible labels. Reuse its routes and accessibility.

## Asset and scene contract

- New world 1 artwork: 1800 x 5400 source canvas (within brief 1440–2160 x 3200–6000). WebP main scene, transparent PNG/WebP dynamic objects. Background must contain no labels, numbers, stars, locks or progress indicators.
- Six layers: sky/distant scenery; mountains and terraces; continuous stair (may be baked into main scenery); doors and dynamic objects; effects; native interactive UI. No crop of the reference. All ten lessons ascend from bottom to top; use relative coordinates. AcademySceneLayout is a **draft** anchor grid and must be calibrated to actual artwork. Boss anchors not chosen until real eligibility conditions mapped. No geometry claimed final.
- Ten themes from brief: instrument preparation (academy entrance); posture/hands (music room); sound (blue crystal cave); white/black keys (keyboard terrace); note names (scrolls); keyboard (library); octaves (violet crystals); fingering (magic forest); pitch (observatory); first melody (gold castle).
- A single continuous scene, no card frames, no detached staircase images. Future native door and plaque share action; auto-scroll to actual next lesson only after measured layout. Preserve navigation, locked prerequisites, counts of lessons/stars/victories. Ensure tap targets, readable text, no overlap at narrow widths, aspect ratio without cropping, no janky scroll, optional animation. Keep original map usable until art and renderer ready.

## 3.8.63 implemented

Approved 11 color tokens, dark cut-corner lesson plaques, dark navigation gradient and five-state mapping, normalized draft anchor contract and tests. Existing light theme retained for nav. Existing map remains as temporary fallback; no new art, continuous path, boss integration, auto-scroll or final UI in this commit. No changes to lesson IDs, progress storage, or MIDI. No APK until signing setup. Next: create original world 1 art to calibrated anchors and implement full scene renderer.
