# Delivery and publishing policy

This is part of the `yt-longform` Agent Skill.

## Owner rule — the agent never publishes SEX DIARY videos

The owner uploads, schedules and publishes every SEX DIARY video manually. **The AI agent must never upload, schedule or publish a SEX DIARY video,** whatever the model, agent or platform. That means it never calls any upload, scheduling, thumbnail-update, metadata-update or playlist action on YouTube, directly or through any connector or API.

The agent's job ends at **verified files plus the SEO package**:

- the final video;
- the review preview;
- the thumbnail file;
- the title, description, chapters and tags as text.

No platform adapter may weaken this rule. For any other channel, the agent still does not publish unless that channel's owner explicitly enables it in their own project instructions.

## Delivery rules (all videos)

1. **The final master is always 1920x1080 (1080p), 16:9 landscape,** at the original frame rate. H.264 and AAC 48 kHz stereo are the defaults.
2. **1280x720 is for review previews only.** A 720p preview is never the final video.
3. **The approved 1080p master is authoritative and preserved unchanged.**
4. **If the master exceeds a file-size limit the owner names,** make a separate 1080p copy:
   - H.264 at about 12–16 Mbps at 1080p30;
   - AAC stereo;
   - the same duration and frame count.
   Verify it with the checks in `QUALITY_CONTROL.md`. Never drop to 720p to meet a limit.
5. **Production order:**
   1. script and narration check;
   2. the full video, verified;
   3. the review preview;
   4. the owner's approval (for a new or materially revised production);
   5. the final 1080p master;
   6. an upload copy, if needed;
   7. the thumbnail file and the SEO package.
   **Stop here.** The owner publishes.
6. **Supporting deliverables for 3.1 projects:**
   - the verified caption file (`captions/captions.srt`);
   - the master timeline;
   - the gate results from `scripts/validate_project.py`;
   - the verification report;
   - for 3.2 projects, `<episode>/assets/ATTRIBUTION.md`: its credits section goes into the video description the owner
     publishes, and the asset manifest stays with the project.
   They stay in the project folder, never in a shared repository. The first-pass preview is a review file only and
   is never delivered as the master.
7. **Never expose** tokens, credentials or signed URLs, and never put private project media in shared repositories.
