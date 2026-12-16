# Toon Episodes – daily run

This is the checklist for the scheduled task that makes one part every morning. Write in English for everything that gets published; write to the user in German.

## Fixed facts

- **OpenArt:** project "Personal Project" (`iNWxhQyKj6gU9n8D1ZBy`), folder "Toon Episodes" (`OdG3SWuM80CqCVY7t5QU`). Always pass both ids on every generate call. This is where the user chose to save; do not ask again.
- **Models:** stills with Seedream 5.5 (`byte-plus-seedream-5-5`), 1K, 9:16 (about 9 credits each). Clips with Vivix W1 (`vivix-w1`) image2video, 720p, 9:16, 5 s (25 credits each). Budget per part: about 12 images + 4–5 clips ≈ 225–250 credits. Never generate a mode that is not affordable; stop and report instead.
- **Character consistency:** for every image showing a recurring character, use image2image with that character's reference. Leo's reference is `resource:jmgF89sDaUCQzfR8UbQt`. When a new main character appears (Ruth, or the lead of a new story), first make one full-body reference image and record its resource id in the story's `characters.json`.
- **Voice-over:** free, local Kokoro TTS. The environment's setup script installs it in `/opt/tts` (python) and `/opt/kokoro` (model). Narrator voice `am_michael`, speed 0.95. Other speakers may use another voice (e.g. `bf_emma` for Ruth).
- **Downloads:** results come from `cdn.openart.ai`; uploads go to `uploads.buffer.com`. Both are allowed in the "abc" environment.
- **Edit:** `python3 tools/edit_part.py <spec.json>` builds `full.mp4` (must be ≥ 60 s, aim 65–70 s). It also writes `short_a.mp4`/`short_b.mp4`; these are **not used** any more. See `stories/floor-4/part-1/spec.json` for a complete example. Check a contact sheet of frames before uploading. The video shows **no part number or story label** (leave `tag` and `short_b_label` out of the spec); the part number appears only in titles and captions, and the end card says "Part X tomorrow".
- **Buffer organization:** "My organization" (`6b215eeddb3b5220853b127f`). Channels:
  - YouTube "Toon Episodes" `6b216228b77058c040d2fe35` – type short, categoryId "1", isAiGenerated true
  - TikTok "toon_episodes" `6b2162deb77058c040d304d7` – isAiGenerated true
  - Instagram "toon.episodes" `6b225e98b77058c040e34d82` – type reel, shouldShareToFeed true, isAiGenerated true
- **One video for all platforms:** YouTube, TikTok and Instagram all get the same `full.mp4`. Buffer allows only **1 YouTube post per day** on this channel (refused a second one on 2026-12-16), so there is no A/B split: one YouTube Short per day with the whole part (Shorts may be up to 3 min). Use the "YouTube A" title from the script with "(Part X)" instead of "(Part XA)", and a description that ends with "Part X+1 tomorrow." (or "Final part" for the last one).
- **Posting times (Europe/Berlin):** YouTube 16:30 · TikTok 18:00 (Saturday 11:00) · Instagram 19:30 (Saturday 20:00).
- **Posting-time review (once, on the run of 2026-12-30):** before scheduling, use Buffer `get_aggregated_post_metrics` / `list_posts` with metrics for the last ~2 weeks per channel. Compare views and engagement by weekday and posting hour, move the times above where posts did clearly better (keep changes small, at most ±2 h per step), write the new times here, and tell the user in the summary what changed and why.
- **No drafts:** the user decided on 2026-12-16 to skip the approval week. Schedule every post directly (`mode: customScheduled`, `schedulingType: automatic`, no `saveToDraft`) for today at the times above; nobody approves them by hand.
- **Captions:** titles, captions and hashtags are in each story's `script.md`. New stories need the same: a hook title, a short caption with "Part X of N", 3–5 hashtags incl. `#toonepisodes`, and an AI note ("AI-assisted animation" / "made with AI tools").

## Steps

1. `git fetch origin claude/tender-lovelace-hsat3q && git checkout claude/tender-lovelace-hsat3q` (all scripts, tools and records live on this branch).
2. Find the next part: read `stories/progress.json`. If the current story is finished, write the next story first (see "New story").
3. Write the part's `spec.json` from the shot list and voice-over in the story's `script.md`.
4. Generate the stills (one `openart_generate_image_batch`) and then the clips (one `openart_generate_video_batch`). Poll with `openart_creation_get` until all are COMPLETED. Download them with curl into a fresh scratch folder named after the part.
5. Run the editor, look at a contact sheet of frames, fix obvious problems (wrong character, unreadable text) by regenerating only that image.
6. Upload `full.mp4` once with Buffer `upload_asset` (file + PUT with curl), then create the three posts (YouTube, TikTok, Instagram) with that same asset for **today** at the times above.
7. Save `stories/<story>/part-N/spec.json` and `production.json` (OpenArt ids, credits used, Buffer post ids, known issues), update `stories/progress.json`, commit and push to `claude/tender-lovelace-hsat3q`.
8. Finish with a short German summary for the user: which part, the three post times, credits used and left, anything that went wrong.

## New story

When `progress.json` says the current story has no parts left:

- Write a new original mystery story in the same style (3–4 parts, ~65–70 s each, each part ends on a cliffhanger). The previous story's last part sets up the next one (Floor 4 ends on a new elevator button "13", so the next story is "Floor 13").
- Keep the style bible from `stories/floor-4/script.md` (2D cartoon noir, indigo/teal/amber). New characters get a description and a reference image.
- Save it as `stories/<slug>/script.md` in the same layout as Floor 4, with the posts section for all three posts (YouTube, TikTok, Instagram).

## If something fails

- Not enough OpenArt credits, a channel disconnected in Buffer, or a blocked host: do not post half a part. Make nothing more, and report in German what is missing and what the user must do.
- If a generation fails once, retry it once; then use a still with a camera move instead of the clip.
