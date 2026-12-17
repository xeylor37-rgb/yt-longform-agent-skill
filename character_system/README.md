# character_system — the SEX DIARY character library

This is part of the `yt-longform` skill, and it is mandatory for SEX DIARY films produced with Lemo-Opuscar.

The governing document is [`../references/CHARACTER_DESIGN_BIBLE.md`](../references/CHARACTER_DESIGN_BIBLE.md).

| path | contents |
| --- | --- |
| `rig/cast.js` | data for all 14 characters: palette, hair, facial hair, marks, garment, props, default pose and expression |
| `rig/chibi_rig.js` | canvas-2D renderer: `drawCharacter(ctx, id, state)`, plus the `EXPRESSIONS` (10) and `POSES` (16) libraries |
| `rig/three_actor.js` | `ChibiActor`, the 2D-in-3D integration for three.js (billboard, shadows, occlusion, light, tint) |
| `core_characters/` | one sheet per core character (7) |
| `supporting_characters/` | one sheet per supporting character (7) |
| `expressions/EXPRESSIONS.md` | the expression system |
| `poses/POSES_AND_ACTIONS.md` | the pose library and interaction patterns |
| `costumes/COSTUME_RULES.md` | garment types, the period check, anachronisms |
| `color_guide/COLOR_GUIDE.md` | palette families and hex values |
| `animation_rules/ANIMATION_RULES.md` | animation rules |
| `animation_rules/2D_IN_3D_INTEGRATION.md` | the integration checklist |

## Visual reference

- **Visual authority:** the approved sheet `Headphone-Free Narrator Character Sheet.png`.
- **Where it lives:** [`../assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png`](../assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png).
- **Rendered output:** the rig's own render of the full cast is at `../examples/character_scene_examples/expected_output/`.
