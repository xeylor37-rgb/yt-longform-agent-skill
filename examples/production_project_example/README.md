# Example 3.1 production project

**This is example data.** It holds the project data of a 6-beat, about 30-second sequence ("who wrote the Kama Sutra?").

- **What it shows:** the 3.1 formats working together.
- **What is synthetic:** the narration measurements and timings. The narration file is not included, because media is never bundled with the skill.
- **Not a production:** the timings and sources illustrate the format only.

| file | what it shows |
| --- | --- |
| `project.json` | 3.1 marker, features, the original-narration policy, fps, head and tail |
| `visual/visual_style.json`, `visual/visual_style_guide.md` | a filled style definition for a SEX DIARY film |
| `visual/anchors.json` | the anchor hierarchy, status `proposed`: no owner approval is recorded, so the render gate fails, as it should |
| `production/beat_manifest.json` | 2 sections and 6 beats: 4 narration and 2 visual-only, one of them filling a natural pause. Each has a production record. |
| `audio/audio_analysis.json`, `audio/alignment.json` | a measured-format analysis, and a sentence-level alignment (confidence medium) |
| `production/timeline.json`, `captions/captions.srt` | built by `scripts/build_timeline.py`, with 2 interpolated caption chunks labelled as such |

To try it:

```sh
python3 scripts/validate_project.py examples/production_project_example                  # plan gate: passes, with open items
python3 scripts/validate_project.py examples/production_project_example --gate timeline  # fails: narration file not present
python3 scripts/validate_project.py examples/production_project_example --gate render    # fails: anchors not approved, QC not run
python3 scripts/build_timeline.py examples/production_project_example                    # rebuilds the same timeline
```
