# Toon Episodes – daily run

This is the checklist for the scheduled task that runs every morning. Write in English for everything that gets published; write to the user in German.

Since 2026-12-17 **five stories run in parallel** (slots A–E; D = fruit drama, E = banknote family drama, both added by the user that day). Every day the task makes **one new part of each running story** (5 videos per day). TikTok and Instagram get all of them every day. YouTube allows only one post per day through Buffer, so YouTube gets one part per day from a queue, finishing one story before starting the next.

## Fixed facts

- **OpenArt:** project "Personal Project" (`iNWxhQyKj6gU9n8D1ZBy`), folder "Toon Episodes" (`OdG3SWuM80CqCVY7t5QU`). Always pass both ids on every generate call. This is where the user chose to save; do not ask again.
- **Quality standard (user asked for high quality on 2026-12-16):**
  - Stills: Seedream 5.5 (`byte-plus-seedream-5-5`), **1.5K**, 9:16 (16 credits each). Write rich, specific prompts with the story's style bible.
  - Clips: Vivix W1 (`vivix-w1`) image2video, **1080p**, 9:16 (10 credits per second). **Since 2026-12-17 (user: "more video, not just pictures with zoom") nearly every shot is a clip**: at least 10 of ~12 shots, only inserts (phone screens, notes, clocks, photos) stay stills. Each clip's `duration` = its shot's voice-over length rounded up (5–10 s); start frame = that shot's still; prompts describe real action. See `docs/writing-guide.md` → Motion rules.
  - Music: one OpenArt `text-to-music` track per story (75 s, mp3), in the style `docs/writing-guide.md` → Sound rules names (no copyrighted or trending songs), made once when the story starts, saved as `music.mp3` in each part's download folder. Its URL is in the story's `characters.json` under `"music"`, so later parts download it again (no new credits).
  - Budget per part: about 12 start frames (~190) + ~60 s of 1080p clips (~600) ≈ 800 credits; 3 parts ≈ 2,400 credits per day.
  - Decided 2026-12-16: keep all 3 stories at this full quality, even though the credits last only until about 2026-12-30. Do not cut clips to save credits unless the user says so. (On 2026-12-17 the user asked for even more motion; with ~2,400 per day the credits last only about 8 days from 2026-12-17's ~20,700.)
- **Character consistency:** for every image showing a recurring character, use image2image with that character's reference (`characters.json` of the story). When a new character appears, first make one full-body reference image (1.5K) and record its `resource:` id in `characters.json`.
- **Voice-over:** free, local Kokoro TTS (`/opt/tts` python, `/opt/kokoro` model). Each story's style bible names the narrator voice and the other voices.
- **Downloads:** results come from `cdn.openart.ai`; uploads go to `uploads.buffer.com`. Both are allowed in the "abc" environment.
- **Edit:** `python3 tools/edit_part.py <spec.json>` (run from the repository root) builds `out/full.mp4` in the spec's `workdir`. Spec keys: `captions: true` (voice-over subtitles in the lower third; punch overlays move to the top third), `grade: true` (contrast, sharpening, vignette, light grain), `music` (path) and `music_volume` (0.12–0.16), `pause` 1.0. Leave out `split_after`, `tag` and `short_b_label`. Each video must be **≥ 62 s** (aim 63–70 s); if shorter, raise `pause` or add `tail` to the last segment. Look at a contact sheet of frames before uploading. See `stories/dead-air/part-1/spec.json` and `stories/seen/part-1/spec.json` for complete examples.
- **The video shows no part number or story label**; the part number appears only in titles and captions, and the end card says "PART X TOMORROW" (last part: "NEW STORY SOON").
- **Buffer organization:** "My organization" (`6b215eeddb3b5220853b127f`). Channels:
  - YouTube "Toon Episodes" `6b216228b77058c040d2fe35` – type short, categoryId "1", isAiGenerated true, privacy public
  - TikTok "toon_episodes" `6b23f24fb77058c040fbab52` – isAiGenerated true
  - Instagram "toon.episodes" `6b225e98b77058c040e34d82` – type reel, shouldShareToFeed true, isAiGenerated true
  - Channel ids change when a channel is reconnected (TikTok was reconnected on 2026-12-17 and its scheduled posts were lost). Run list_channels at the start of every run and use the ids it returns; if one differs from this list, use the new one, update this file, and check that yesterday's scheduled posts still exist.
- **Posting times (Europe/Berlin), by slot** (slots are listed in `stories/progress.json`):

  | Slot | TikTok | Instagram |
  |---|---|---|
  | A | 18:00 | 19:30 |
  | B | 20:00 | 21:00 |
  | C | 22:00 | 22:30 |
  | D | 16:00 | 17:00 |
  | E | 14:00 | 15:00 |

  **TikTok for slots D and E (fruit and banknote series) uses `schedulingType: "notification"`** (user's wish 2026-12-17): Buffer reminds the user on their phone at that time, and they publish in the TikTok app and add the TikTok sound "SOM Original – ALLEX23" there (Buffer can't attach TikTok sounds). All other posts stay `automatic`. Mention in the summary that those two TikToks wait for the user.
  **These reminder TikToks get a voice-only video** (user's wish 2026-12-17: no music and no clip sound under it, they add the sound themselves): put `"voice_only_version": true` in the spec; `tools/edit_part.py` then also writes `out/voice_only.mp4`. Upload it as its own Buffer asset and attach it to the TikTok reminder post only. Instagram and YouTube keep `out/full.mp4` with music.

  YouTube: one post at **16:30**.
- **YouTube queue:** `stories/progress.json` → `youtube_queue` holds every finished part not yet on YouTube, with its Buffer video asset id, title and description. Each day post exactly **one** entry: the lowest part of the story that comes first in `youtube_story_order` (so one story is finished on YouTube before the next one starts). Move it to `youtube_posted`. Add today's new parts to the queue first. Buffer asset ids stay valid, so no re-upload is needed.
- **Posting-time review (once, on the run of 2026-12-30):** before scheduling, use Buffer `get_aggregated_post_metrics` / `list_posts` with metrics for the last ~2 weeks per channel. Compare views and engagement by weekday, posting hour and story, move the times above where posts did clearly better (keep changes small, at most ±2 h per step), write the new times here, and tell the user in the summary what changed and why.
- **Buffer limit: 10 scheduled posts at a time** (free plan, `get_account` → `limits.scheduledPosts`). 5 parts = 10 TikTok/Instagram posts + 1 YouTube = 11. Until the user upgrades Buffer: schedule in order of time; when Buffer refuses one for the limit, publish that post right away instead (`mode: shareNow`, Instagram first, never the D/E TikToks) and say so in the summary. If `limits.scheduledPosts` is higher, ignore this.
- **No drafts:** the user decided on 2026-12-16 to skip approvals. Schedule every post directly (`mode: customScheduled`, `schedulingType: automatic`, no `saveToDraft`) for today at the times above.
- **Captions:** titles, captions and hashtags are in each story's `script.md`. New stories need the same: a hook title, a short caption with "Part X of N", 3–5 hashtags incl. `#toonepisodes`, and an AI note ("AI-assisted animation" / "made with AI tools").

## Steps

1. `git fetch origin claude/tender-lovelace-hsat3q && git checkout claude/tender-lovelace-hsat3q`.
2. Read `stories/progress.json`. **Cross-check it with Buffer** (`list_posts` on the TikTok channel for the last 3 days): if a part was posted that `progress.json` does not list (an earlier run could not push), count it as done, add it to the YouTube queue / posted lists from the Buffer posts, and continue with the next part. Never make or post a part twice.
   **Check the state of every post, not only today's plan** (user's wish 2026-12-17): list all Buffer posts of the last 3 days on all three channels, including status `scheduled`, `sent`, `error`, and posts with `via: "network"` (posts made directly in the TikTok/Instagram app, which Buffer imports). Use them to answer: which parts are already live on each platform, which reminder TikToks the user has already posted by hand (Buffer marks a reminder `sent` when it notifies, so the user's own app upload shows up as a `via: "network"` post with the same caption; it can take a while to appear), and which scheduled posts are still pending or failed. Before scheduling, delete or skip any still-scheduled post for a part that is already live (the user sometimes posts early by hand), and never create a second reminder for a part that already has one. Report anything unclear in the summary instead of guessing.
   Check the OpenArt balance (`openart_account_get`). If it is below ~4,000 credits (5 parts ≈ 800 each), make only as many parts as the balance covers (slot A first) and tell the user.
3. For each slot (A, B, C): find the story's next part. If its story is finished, write a new story first (see "New story") and put it in that slot.
4. **OpenArt runs at most 8 videos at once** (Pro plan): submit clips in waves of 8, poll, then submit the next wave; images can run 16 at once. Read `docs/writing-guide.md`. For each part: apply the story's "Upgrade" section if it has one, re-read the part as a viewer and fix its two weakest lines (writing guide → Script rules), then write `spec.json` from the script; generate the stills (one `openart_generate_image_batch` per part), then the clips (one `openart_generate_video_batch`); poll with `openart_creation_get` until COMPLETED; download with curl into a fresh scratch folder per part, together with the story's `music.mp3`. Submit all batches first, then poll, so the three parts are made in parallel.
5. Run the editor for each part, look at a contact sheet, regenerate only broken images (wrong character, garbled text, extra limbs).
6. Upload each `full.mp4` once with Buffer `upload_asset` (file + PUT with curl). Create TikTok and Instagram posts for each part at its slot's times. Add each part to `youtube_queue`, then post today's one YouTube entry (see "YouTube queue").
7. Save `stories/<story>/part-N/spec.json` and `production.json` (OpenArt ids, credits used, Buffer post and asset ids, known issues), update `stories/progress.json`, commit and push to `claude/tender-lovelace-hsat3q`. If the push is refused (repository not attached to the run), say so in the summary: the user has to add the repository `arianpleissner-hub/abc` to the scheduled task in claude.ai. Step 2's Buffer check keeps tomorrow correct anyway, but a newly written story script would be lost.
8. Finish with a short German summary for the user: which parts, post times, which part went to YouTube, credits used and left (and roughly how many days they last), anything that went wrong.

## New story

When a slot's story has no parts left:

- **Slots D and E keep their format** when a story ends: D = a new fruit-character drama on The Counter (see `stories/spoiled/script.md` style bible), E = a new banknote-family story (see `stories/the-nine/script.md`). Slots A–C:
- **Genre (user's wish, 2026-12-16):** every new story is a love / relationship story for a young-adult audience: attractive characters, cinema look (the "Seen" style bible: cinematic stylized 3D animated feature film), non-explicit. A mystery or supernatural twist is welcome, but the core is always the relationship.
- **Polarizing:** build every part around a moral dilemma viewers argue about (forgive or leave, tell the truth or keep the secret, best friend or partner). End each caption with a short question that makes people pick a side, e.g. "Team Ava or Team Noah? 👇" or "Would you forgive him? 👇". Never hateful, never about real people or groups.
- **Connected universe:** all stories happen in the same world. Reuse places (Harrow Bay, KWLR 89.3 radio, the Halverson building, the city of Seen) and let characters cross over: a cameo of an earlier lead, a side character becomes the next lead, a radio call on Mia's show, a package delivered by Leo. Mention the link in the caption ("Mia from Dead Air is back 👀"). Keep a short list of who knows whom in `stories/universe.md` and update it with each new story.
- Ideas queued: Leo (courier, Floor 4) x Mia (radio host, Dead Air) love story after both finish; Jade's own story after Seen.
- 4 parts, ~65 s each, every part ends on a cliffhanger.
- Save it as `stories/<slug>/script.md` in the same layout (style bible, characters, shot list per part with VIDEO/STILL, voice-over, posts for TikTok, Instagram and YouTube) and create `characters.json` with references (made in the 3D style), voices and the music URL.
- Add the slug to `youtube_story_order`.

## If something fails

- Not enough OpenArt credits, a channel disconnected in Buffer, or a blocked host: never post half a part. Post the parts that are complete, make nothing more, and report in German what is missing and what the user must do.
- If a generation fails once, retry it once; then use a still with a camera move instead of the clip.
- Buffer refuses a post: report the exact message; do not retry the same post more than once.
