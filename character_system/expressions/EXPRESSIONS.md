# Expressions

All ten expressions use the same face construction:

- two oval dot eyes, set at the head's centre line;
- two bar brows, about 6.5 units above the eyes;
- one small mouth, about 10.5 units below the eyes;
- no nose.

Only brow angle and lift, eye shape and mouth shape change. The source is `rig/chibi_rig.js` → `EXPRESSIONS`.

On women (long hair), the brows are thin curved arcs and the lashes are added. The rules are otherwise identical.

| key | brow tilt / lift | eyes | mouth | reading |
| --- | --- | --- | --- | --- |
| `neutral` | +8° / 0 | dots | line | attentive, resting |
| `thinking` | +14° / −1, right brow +3° | dots looking up and to the side | flat | pondering. Pair with the `think` pose (hand at chin) |
| `surprised` | −14° / +3 | wide white, small pupils | red "O" | reveal, myth-buster |
| `curious` | +6° / +1, right brow −9° (raised) | dots looking forward | small | question, interest |
| `confident` | +17° / −1 | half-lidded | smirk | authority, certainty |
| `happy` | −8° / +2 | closed upward arcs | open grin, blush | joy |
| `smiling` | +2° / +1 | closed arcs | small smile | warmth, greeting |
| `concerned` | −17° / +1.5 | dots | frown | worry, caution |
| `serious` | +19° / −1.5 | dots | flat | gravity, correction |
| `explaining` | +12° / +0.5 | dots | animated open/closed | talking to camera or to another character |

## Usage rules

- **Choose by the line, not by the character.** Use the narration word alignment, and switch on the word that motivates the change.
- **Hold each expression for at least 0.6 s.** Don't flicker.
- **Speaking.** Pass `speaking: true` only to the character who is talking. Its mouth then alternates at its own syllable rate.
- **Readability.** Expressions must read at a 120 px head height. Test with the expression sheet in `examples/character_scene_examples/consistency_test` (t = 5 s).
- **Character defaults.** Every character has a default expression in `cast.js` (`defaultExpr`), used when a shot does not specify one.
