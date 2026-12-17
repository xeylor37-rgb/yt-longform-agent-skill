# Poses and actions

The source is `rig/chibi_rig.js` → `POSES`. Each pose is a function `(t, seed)`. The seed comes from the character's id (plus `instance`), so two characters playing the same pose move at different rhythms.

## Library

| pose | seat | action | use for |
| --- | --- | --- | --- |
| `idle` | stand | breathing bob, head drift, relaxed arms | anyone not acting |
| `explain` | stand | raised palm-up hand moving with the speech | talking, presenting an idea |
| `point` | stand | arm extended to a target | maps, objects, other characters |
| `think` | stand | hand at chin | questions, doubt |
| `read_stand` | stand | pothi held at the chest | reading aloud, quoting the text |
| `present` | stand | prop offered forward | presenting a manuscript, herb or instrument |
| `stand_proud` | stand | wide stance, fist at hip | royalty, authority |
| `listen_stand` | stand | hands folded, periodic nod | an audience on its feet |
| `observe` | stand | hands clasped low, head turned | background witnesses |
| `greet` | stand | waving raised hand | arrivals and greetings |
| `teach` | stand | pointing to a chart | lessons |
| `walk` | stand | stride cycle driven by `phase`, a bob on each step | movement through sets |
| `write` | stool | stylus moving over a pothi at a low desk | Vātsyāyana composing |
| `read_seated` | cross-legged | reading on the floor | study scenes |
| `listen` | cross-legged | hands in lap, nods | audiences, students |
| `discuss` | cross-legged | gesturing hand | two-person debates |

## Interaction patterns

- **Conversation:**
  - place the pair about 1.0–1.4 m apart and set one to `facing: -1`;
  - the speaker uses `explain` or `discuss` with `speaking: true`;
  - the listener uses `listen` or `listen_stand` with `curious`, `thinking` or `neutral`;
  - swap them on the dialogue turns.
- **Teaching:** the teacher uses `teach` or `explain`; the students use `listen` or `read_seated`, seated in an arc facing the teacher.
- **Presentation:** the giver uses `present`; the receiver uses `observe`, then a `smiling` or `confident` reaction about 0.5 s after the gesture.
- **Walk-and-talk:** both walk at the same ground speed, offset by half a stride via `phase`.

## Arm specification (for new poses)

- **`{ a: [shoulderDeg, elbowDeg] }`** is forward kinematics:
  - 0° hangs down, 90° points toward the facing direction, 180° points up;
  - the elbow angle is added to the shoulder angle.
- **`{ to: [x, y] }`** is a two-bone inverse-kinematics hand target, in rig units:
  - the feet are at y = 0 and the head centre is at y = −79;
  - the shoulders are at (4, −55) for the front arm and (−8, −55) for the back arm.

When you add a pose, add it to this table and to the pose sheet in the consistency test.
