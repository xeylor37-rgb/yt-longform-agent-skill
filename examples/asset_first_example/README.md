# Asset-first example (3.2)

Data only, no media. It shows the two 3.2 additions to a project, using the beats of
[`../production_project_example/`](../production_project_example/README.md):

| file | what it shows |
| --- | --- |
| `asset_manifest.json` | the format of `assets/asset_manifest.json`, with two planned (not yet downloaded) assets |
| `beat_visual_sources.json` | a `visual_source` for each beat, including one justified `custom_3d` beat |

Both files validate against `schemas/asset_manifest.schema.json` and the `visual_source` part of
`schemas/beat.schema.json` (checked by `tests/test_v32.py`).

## The commands, in order

```
python3 scripts/new_episode.py --root episodes --number 2 --title "Who wrote the Kama Sutra?" --narration <original recording>
cd episodes/sex-diary_ep02_who-wrote-the-kama-sutra
python3 <skill>/scripts/analyze_narration.py <original recording> --id narration_01 --out audio/audio_analysis.json
python3 <skill>/scripts/asset_fetch.py search --provider openverse --kind image --query "Jain temple carving"
python3 <skill>/scripts/asset_fetch.py get . --provider openverse --kind image --id <id from the search> --asset-id temple_carving_jaisalmer
python3 <skill>/scripts/asset_fetch.py get . --provider polyhaven --kind texture --id sandstone_blocks_05 --asset-id sandstone_blocks
python3 <skill>/scripts/asset_optimize.py .
python3 <skill>/scripts/build_timeline.py .
python3 <skill>/scripts/build_preview.py .
python3 <skill>/scripts/validate_project.py . --gate timeline
```

The preview at `preview/first_pass_preview.mp4` is for review only. The credits to paste into the video description
are in `assets/ATTRIBUTION.md`.
