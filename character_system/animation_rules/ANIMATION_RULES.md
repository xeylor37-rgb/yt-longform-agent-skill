# Animation rules

1. **Always alive.** Every visible character runs its pose function every frame, so idle breathing and head drift never stop. Blinks are automatic and on independent phases.
2. **No identical motion.** Rhythms come from each character's seed. To duplicate a role, pass a unique `instance` key.
3. **Feet never slide.** Ground speed while walking is about 0.6 m/s at the default phase rate (`phase = t * 2.1`). To move faster, raise the phase rate proportionally.
4. **Turn by flipping.** Turning is a `facing` flip on a frame where the character is mid-step or at a cut. Never mirror a character during a static hold.
5. **Act on the word.** Changes of expression and pose are keyed to word times from the narration alignment (`align.json`).
   - Lead with the head or expression 2–4 frames before a large gesture.
   - Hold each state for at least 0.6 s.
6. **One focal performer per beat.** The others react in a small way: a nod, a glance, or `observe`.
7. **Interaction staging.** Two characters in conversation are about 1.0–1.4 m apart, face each other, and alternate between speaker and listener on dialogue turns.
8. **Camera.** Keep camera elevation within about ±35° of the figures' eye line, because billboards are 2D. For top-down shots, use 2.5D layers or cut away.
9. **Symbolic intimacy only.** Show it with distance, objects (a garland, a lamp, a closed door) and light. Never show physical intimacy.
10. **Determinism.** Everything is a pure function of `t`, which Lemo-Opuscar's frame-exact renderer requires. Do not use `Math.random()` or wall-clock time.

See [2D_IN_3D_INTEGRATION.md](2D_IN_3D_INTEGRATION.md) for scene integration.
