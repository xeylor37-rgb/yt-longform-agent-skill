# Character scene examples

| path | what it is |
| --- | --- |
| `consistency_test/index.html` | A Lemo-Opuscar page that renders, by timeline position: the cast line-up (0–4 s), the expression sheet (4–8 s), the pose sheet (8–12 s), and a procedural 2D-in-3D courtyard with a moving camera, sun shadows, a desk and a pillar as occluders, and five characters acting (12–20 s). It uses no external assets. |
| `consistency_test/run_test.sh` | Builds a self-contained film folder (copying `character_system/rig/*.js`) and renders stills at t = 1, 5, 9, 14 and 19 s with `core/render/still.mjs`, plus a contact sheet. It takes about a minute. |
| `expected_output/` | The approved results of that test (1280 px JPEGs, rendered 2026-12-16 with Lemo-Opuscar 439b98af08b0). Compare new runs against them. |
| `scene_cast_example.json` | A template for the per-shot cast plan (workflow steps 2–6). |

To run the test from Git Bash:

```sh
sh yt-longform/examples/character_scene_examples/consistency_test/run_test.sh /path/to/out
```

Set `LEMO=/path/to/lemo-opuscar` if the library is not at `~/lemo-opuscar`.

For a full 3.1 project (style, anchors, beats, narration analysis, alignment and timeline), see [`../production_project_example/`](../production_project_example/README.md).
