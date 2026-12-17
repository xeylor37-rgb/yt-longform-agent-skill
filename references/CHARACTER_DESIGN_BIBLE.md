# SEX DIARY — Character Design Bible

**Status:** mandatory for every SEX DIARY film made with `yt-longform` + Lemo-Opuscar.
**Version:** 1.1 (2026-12-16)

**Visual authority:** the approved sheet `Headphone-Free Narrator Character Sheet.png`.
- It is included in this package as [`../assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png`](../assets/character_reference/sex_diary_character_sheet_v1_headphone_free.png): 1536x1024 PNG, SHA-256 `7d62db31dcb7003dfae9…` (full hash in `SHA256_MANIFEST.txt`), approved on 2026-12-16 as the corrected sheet with a headphone-free Narrator.
- It was copied unchanged from the owner's reference folder. It is the only approved sheet; superseded sheets are never included.
- Some lettering on the sheet is garbled. Read character names and roles from this bible, not from the image text.
- Where this bible and the sheet disagree, the sheet wins, with two deliberate exceptions noted below: the Astrologer's ear-discs and the style-panel hat.

**Code authority:** `character_system/rig/`.
- `cast.js` holds the data.
- `chibi_rig.js` draws the characters.
- `three_actor.js` integrates them into 3D.

Every character in a film is drawn by this rig from `cast.js`. Nothing else may produce a character.

---

## 1. Art style (all characters)

**Look:** chibi-inspired historical cartoon in a stick-figure style.

| element | rule |
| --- | --- |
| head | Large, perfectly round, cream `#F8E4CD`. About 42 of the 125 cm figure height (about 1:3 head-to-body). Same radius for every adult; the Student and Sakha are drawn at 94 %. |
| outline | One uniform dark ink line, `#1B1512`, the same weight on every character. No sketchy or variable lines. |
| face | Minimal: two black oval dot eyes, simple bar brows that carry most of the acting, and a small mouth. No nose. No ears drawn, except for earrings and ear studs. |
| body | Small trapezoid torso fully covered by the costume, with a belt or sash at the waist. |
| limbs | Thin black stick arms and legs. Mitten or dot hands. Small black oval feet. |
| colour | Flat cel fills. One shading pass in 3D comes from the key light (section 9); no painted gradients on the costume. |
| tone | Warm, friendly and educational. Expressive acting, never grotesque. |

Readability at small sizes is a hard requirement. Each expression must still read at a 120 px head height (a 1080p wide shot).

## 2. Identity and consistency rules

1. **One design per character, forever.** Hair, facial hair, marks (tilak or bindi), costume colours and accessories are fixed by `cast.js`.
   - Never redesign a character for a scene.
   - Never generate a "new version".
   - Never mix parts of two characters.
2. **Same construction for everyone.** Only these may differ between characters:
   - hair, headwear, facial hair and marks;
   - costume shape and colours;
   - lashes, lips and blush on the women;
   - the default prop.
3. **Expressions and poses are shared systems** (sections 6–7). A character's identity must survive every expression, every pose, every lighting setup and every camera angle.
4. **Duplicate figures.** If two instances of one role appear together (for example two guards), give each a distinct `instance` key so their idle timing differs. A named core character appears only once per shot.
5. **Changing the cast.** Before any change to a character, update `cast.js` and this bible together, re-run the consistency test (section 11), and record the change in section 13.

## 3. Core characters

| id | name | role in a film | look (fixed) | palette |
| --- | --- | --- | --- | --- |
| `narrator` | **Narrator (Host)** | Channel guide and storyteller. Speaks to camera and bridges scenes. Default `explain` pose with the `explaining` expression. | Black top bun with a gold band; strong angled brows; thin moustache; pointed black goatee. Saffron drape over the left shoulder, a dark brown under-robe and an ochre waist band. One hand raised palm-up while talking. **NO headphones, headset, earbuds or head microphone — ever.** | `#FB6B11` saffron, `#5A3426` brown, `#B2701C` ochre |
| `vatsyayana` | **Vātsyāyana (Scholar)** | Compiler of the Kama Sutra. Seen writing, reading and teaching. On screen he always carries the tag **"ARTISTIC RECONSTRUCTION — NOT A PORTRAIT"**: no likeness of him survives. | Top bun with a gold band; red vertical tilak; stern brows; full moustache; long pointed goatee. Plain white or cream robe with a V-neck and a tan sash. Props: palm-leaf manuscript (pothi), stylus, low writing desk. | `#F3EEE2` white, `#B9A37E` tan |
| `king` | **Royal Patron (King)** | Royal courts, patronage, elite culture. Confident and composed. | Gold pointed crown with a green central jewel and a red jewel; red tilak; lowered confident brows; moustache and goatee. Maroon cape with gold trim, a purple front robe, a gold-mustard tunic panel, a red belt with a gold clasp and a gold collar. | `#590211` maroon, `#4B2A63` purple, `#D6971B` gold |
| `queen` | **Chief Queen** | Royal consort: household authority, court social life and relationships. Serene and dignified. | Long black hair framing the face; gold headband with a teal maang-tikka; red bindi; lashes; red lips; soft blush; gold drop earrings and necklace. Red sari with a darker-red pallu and gold borders. | `#C00E1F` red, `#D6971B` gold, cream |
| `courtesan` | **Courtesan (Ganika)** | An educated woman of the arts: music, poetry, conversation, social culture. Always shown with dignity, as a cultured professional and never as a sexual object. | Long dark hair with a pink flower over the left ear; gold headband with a red maang-tikka; red bindi; half-lidded confident eyes; lashes; crimson lips; blush; gold earrings. Purple sari with a blue pallu, saffron-gold trim and a crimson blouse. | `#5E2A6E` purple, `#2E4A8C` blue, `#A3122A` crimson |
| `householder` | **Householder (Grihastha)** | Married man: family life, duties, the dharma–artha–kama balance. | Top bun with a gold band; thick brows; prominent handlebar moustache; no beard. Bare upper body covered by an ochre uttariya across the chest from the left shoulder; white dhoti; brown belt. | `#EDE3CC` beige, `#E7A54A` saffron, `#516D38` green (household family) |
| `student` | **Student (Disciple)** | Young adult learner of love, ethics and society. Asks the viewer's questions. | Top bun with a gold band; youthful, clean-shaven, curious. Green wrap tunic with a brown under-layer and a yellow sash; brown satchel carrying rolled manuscripts. Drawn at 94 % scale, but still an adult. | `#516D38` green, `#3B2C1E` brown, `#E3B23C` yellow |

## 4. Supporting characters (reusable roles, not historical individuals)

| id | name | use | look (fixed) | palette |
| --- | --- | --- | --- | --- |
| `pandit` | **Scholar (Pandit)** | Commentary, debate, a senior teacher. | Grey bun with a gold band; long grey beard and moustache; two red forehead dots; blush. Ochre/mustard drape. Holds a pothi. | `#C8822E`, `#A4601F` |
| `vaidya` | **Physician (Vaidya)** | Historical medicine and Ayurveda context. Any health line must be paired with "historical practice — not medical advice". | Saffron wrapped head-cloth; red tilak; clean-shaven. Green tunic with a brown cross-sash. Holds a potted herb. | `#EDA140`, `#5E7A3A` |
| `jyotishi` | **Astrologer (Jyotishi)** | Auspicious timing, calendars, belief systems. Always framed as period belief, not fact. | Navy cap with gold stars; red tilak; **small gold ear studs** (the sheet's large ear-discs read as headphones and are not used); navy robe with a gold-trimmed sash. Holds a brass armillary sphere. | `#2B3F66` navy, `#D6971B` gold |
| `sakha` | **Friend (Sakha)** | Male friend; light, cheerful social scenes and companion dialogue. | Top bun with a gold band; open smile; blush; youthful (94 %). Off-white dhoti with a cream uttariya and a dark sash. | `#F1EADB`, `#2A1D14` |
| `sakhi` | **Female friend (Sakhi)** | Confidante; advice, conversation, social life. | Long hair with a pale pink flower; gold headband with a red maang-tikka; bindi; lashes; blush; gold earrings. Saffron sari with a cream border and a red blouse. | `#E97E24`, `#F2D38A`, `#C8302E` |
| `pati` | **Husband (Pati)** | Marriage scenes, always paired with Patni. | Top bun with a gold band; handlebar moustache. White kurta with a red-and-white waist sash. | `#F3EEE2`, `#B3242A` |
| `patni` | **Wife (Patni)** | Marriage scenes, always paired with Pati. | Long hair; gold headband and maang-tikka; bindi; lashes; red lips; earrings. Orange-red sari with gold borders. | `#F75D17`, `#D6971B` |

All supporting characters are composite educational types. Never name them as real people, and never give them invented biographies presented as fact.

## 5. Costume and colour rules

These are the palette families taken from the sheet's *Costume & Color Guide*. The swatch values below were measured from the sheet.

| family | colours | sheet swatches | members |
| --- | --- | --- | --- |
| Scholar / Sage | white, ochre, brown | `#FBB311` `#CD6B03` | narrator, vatsyayana, pandit |
| Royal / Elite | maroon, purple, gold | `#AF590D` `#751027` | king |
| Female — Queen | red, gold, cream | `#B55805` `#DD1D07` | queen, sakhi, patni |
| Courtesan / Arts | purple, blue, crimson | `#831D3C` `#8A346C` | courtesan |
| Householder | green, beige, saffron | `#664B17` `#748E51` | householder, student, vaidya, sakha, pati |
| General / Guard | blue, red, iron | `#A50C0E` `#24405E` | jyotishi (blue); guards, if a script ever needs them |

**Rules**

- A new incidental figure (crowd member, guard or servant) takes its family palette and must not copy the silhouette of a named character.
- Gold is jewellery and trim only, never a whole garment, except on the King.
- Avoid pure black clothing (it fights the ink outline) and saturated neon colours.
- **Historical safeguard:** the sheet sets the *art style*. It is not evidence of what people wore.
  - For any scene that claims a specific period (for example the Gupta era), check the costume against a documented source first: sculpture, painting or textile scholarship.
  - Adjust only accessories and drape, never the character's identity, and log the source in the film's `asset_licensing_log.csv` notes.
  - Bound books (codices), chairs with backs, and Mughal-era turbans or jamas are anachronisms for an early-first-millennium setting. Use the palm-leaf pothi.
- **The style panel's wide-brimmed hat with a red crown is not used.** It is non-Indian and is not part of any character.

## 6. Expressions (one face construction)

They are implemented in `chibi_rig.js` → `EXPRESSIONS`; the brow tilt is in degrees, with + meaning stern.

| expression | brows | eyes | mouth | when to use it |
| --- | --- | --- | --- | --- |
| neutral | slight angle | dots | short line | default listening, transitions |
| thinking | furrowed, asymmetric | dots looking up and to the side | flat | rhetorical questions, "why?" beats; hand at chin (`think` pose) |
| surprised | raised arcs | wide white with pupils | red "O" | reveals, myth-busting lines |
| curious | one brow raised | dots looking toward the subject | small | the Student's default; set-ups and questions |
| confident | low and firm | half-lidded | smirk | the King; strong claims backed by a source |
| happy | relaxed and lifted | closed arcs | open grin, blush | warm, celebratory lines |
| smiling | relaxed | closed arcs | small smile | greetings, the Queen, Sakhi and Patni at rest |
| concerned | inner ends up | dots | frown | social problems, risks, caution lines |
| serious | flat and stern | dots | flat | Vātsyāyana and the Pandit; corrections, ethics |
| explaining | slight angle | dots | open, animated while speaking | the Narrator's default when talking |

**Speech:** `speaking: true` animates the mouth at a syllable-like rate that differs per character. Only the character who is speaking gets `speaking: true`.

**Blinks** are automatic, and each character blinks on its own phase.

## 7. Poses and actions

They are implemented in `chibi_rig.js` → `POSES`. Each pose is a function of time and a per-character seed, so two characters never move in lock-step.

| pose | seat | description | typical character |
| --- | --- | --- | --- |
| `idle` | stand | breathing bob, small head drift, relaxed arms | anyone |
| `explain` | stand | one hand raised palm-up and moving with the speech | narrator, sakha |
| `point` | stand | arm extended toward an object or map | narrator, patni, student |
| `think` | stand | hand at chin, head tilted | any thinking beat |
| `read_stand` | stand | holds a pothi at chest height, head bowed | pandit, student |
| `present` | stand | offers a manuscript or prop forward with both hands | vaidya, jyotishi, student |
| `stand_proud` | stand | wide stance, fist at hip | king |
| `listen_stand` | stand | hands folded, nodding | pati, student |
| `observe` | stand | hands clasped low, head turned toward the subject | queen, background figures |
| `greet` | stand | raised waving hand | sakhi, sakha |
| `teach` | stand | points at a chart or easel | narrator, pandit, vatsyayana |
| `walk` | stand | stride cycle; `phase` drives the legs; a bob on each step | anyone moving through a set |
| `write` | stool | at a low desk with a stylus; the hand moves as it writes | vatsyayana |
| `read_seated` | cross-legged | reading on the floor | student, pandit |
| `listen` | cross-legged | hands in lap, occasional nod | householder, student |
| `discuss` | cross-legged | gesturing hand; pair two facing each other | courtesan, pandit, student |

**Interaction:** when two characters interact, mirror one with `facing: -1` so they face each other, and stagger their actions:

- the listener nods while the speaker gestures;
- never trigger the same gesture on the same frame.

## 8. Animation rules

1. **Idle never stops.** Every on-screen character breathes and drifts, even when it is not acting.
2. **Different rhythms.** Each character's seed changes its idle and gesture period. Do not override this to sync people up.
3. **Walk speed must match the stride.** At 1.05 strides per second the legs cover about 0.55 m per stride, so ground speed is about 0.6 m/s. Faster travel needs a higher `phase` rate, never sliding feet.
4. **Expression changes** land on the narration word that motivates them (from the word alignment), and hold for at least 0.6 s.
5. **The head leads, the hands follow.** Change the head angle or expression 2–4 frames before a big gesture.
6. **One focal performer per beat.** The speaker gestures; everyone else plays small reactions such as nods, `observe` or `listen`.
7. **Do not perform intimacy.** Romantic topics are shown symbolically: a garland, two figures seated at a respectful distance, a closed door, a lamp. Characters are adults, fully clothed and never sexualised. No sexualised sounds.

## 9. 2D-in-3D integration (mandatory)

These rules are implemented in `three_actor.js` → `ChibiActor`. A character must never look like a sticker on top of the frame.

| requirement | how it is met |
| --- | --- |
| perspective and scale | The figure stands 1.25 m tall in world units (`CHAR_HEIGHT_M`), with the plane origin at the soles. Never scale a character to fill the frame; move the camera instead. |
| camera compatibility | A cylindrical billboard (Y-axis only), so figures stay upright through dollies, orbits and cranes. Avoid camera angles more than about 35° above or below the figure. |
| ground contact | Place the feet exactly on the floor. Add a contact-shadow decal under every figure; it is wider when the figure is seated. |
| cast shadows | `castShadow` with an alpha-tested `customDepthMaterial`, so the shadow is the character's true silhouette and falls in the sun's direction. |
| light direction | The rig darkens the screen side away from the key light and adds a faint warm rim on the lit side (`shade`, computed from `keyDir` each frame). |
| depth and occlusion | The sprite writes depth (`alphaTest` 0.5), so pillars, desks, railings and foreground props correctly hide parts of characters. Stage at least one occluder per set. |
| environment colour | `env.tint` multiplies the cel colours by the scene grade: warm for daylight, amber for lamplight, cool for night. Fog applies. |
| placement | Characters stand on walkable surfaces, keep about 0.6 m of personal space and do not intersect props. Seated poses need a seat or floor mat. |
| post stack | Ambient-occlusion normal passes must hide the sprite planes (`renderOverride`), or AO paints rectangles behind them. This bug was fixed in the Video 1 rebuild. |

**2.5D layered mode:**

- Use it for title cards, explainers and parallax shots: draw `drawCharacter` straight onto canvas layers at three or more depths, with parallax speed proportional to 1/depth.
- Add a soft drop shadow on the ground layer.
- The same identity, expression and pose rules apply.

## 10. Historical and ethical safeguards (on screen and in the script)

- Vātsyāyana: always label him **ARTISTIC RECONSTRUCTION — NOT A PORTRAIT**.
- Every other figure: **ILLUSTRATIVE FIGURE — NOT A PORTRAIT** the first time it appears in a section.
- Characters represent social roles of the period. They do not stand for real people, castes or modern communities. Avoid caste markers beyond what the script documents.
- The Courtesan: show her intellect and artistry (music, painting, conversation, accounts), never seduction.
- Physician, Astrologer and religious content are presented as historical belief or practice, with the narration making that clear.
- Adults only. Fully clothed. No nudity, no suggestive posing, and no "sexual positions" imagery even in symbolic form.

## 11. Consistency check (run before every final render)

1. **Run the rig test.** Run `sh examples/character_scene_examples/consistency_test/run_test.sh <out>`. It renders a line-up of all 14 characters, the expression sheet, the pose sheet and a 2D-in-3D courtyard through Lemo-Opuscar's `still.mjs`. Compare it against the sheet and against `examples/character_scene_examples/expected_output/`.
2. **Check stills from the film itself.** Render stills at the time of every first appearance of each cast member, plus one per set. Check:
   - identity: hair, marks, facial hair, palette;
   - the Narrator has no headphones;
   - feet touch the floor;
   - the shadow direction matches the sun;
   - nothing is cropped by the canvas;
   - no AO halo;
   - the honesty tags are on screen.
3. **Fix any defect in `cast.js`, the rig or shot data and re-render.** Never paint over a defect in post.

## 12. Choosing the cast for a narration

These are steps 2–3 of the workflow in `yt-longform/SKILL.md`.

- **Topic → characters:**

  | topic | characters |
  | --- | --- |
  | the text and its author | vatsyayana, pandit, student |
  | court life | king, queen, courtesan |
  | the 64 arts | courtesan, student, sakhi |
  | marriage | pati, patni, householder |
  | friendship and go-betweens | sakha, sakhi |
  | medicine and belief | vaidya, jyotishi |
  | host segments | narrator |

- **Limit the cast:** at most 4 named characters per shot and at most 3 speaking per section. A character appears only when the narration refers to its role.
- **Write a cast table per scene:** scene, characters, pose, expression, the motivating word, set and honesty tag. Use `examples/character_scene_examples/scene_cast_example.json` as the template.

## 13. Change log

| date | change |
| --- | --- |
| 2026-12-16 | v1.0. Built from the approved headphone-free sheet. Narrator has no headphones. Astrologer's ear-discs replaced by small gold ear studs to avoid any headset reading. The style-panel hat is excluded. Rig, 2D-in-3D actor and consistency test added. |
| 2026-12-16 | v1.1. The approved sheet is bundled in `assets/character_reference/`, and private local paths were removed for the universal Agent Skill package (yt-longform 3.0.0). The designs are unchanged. |
