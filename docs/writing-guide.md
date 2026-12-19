# Toon Episodes – writing, motion and sound guide

The user asked on 2026-12-17 for better-researched scripts, more real motion and a deliberate sound choice. Read this before writing or producing any part.

## What the research says (2026-12-17)

- Storytime TikToks that open with a **cliffhanger** go viral more often than ones that open with a slow tease (Virlo, 16,266 storytime TikToks, Oct–Nov 2026: 33.5 % vs 24.8 % reached a high virality score). Most viewers decide in the first 2–3 seconds.
- Series that work have **daily episodes, a cliffhanger at every end and audience participation**: the AI series "Fruit Love Island" (March 2026, ~300 M views) let viewers vote and pick sides in the comments. Polarizing questions drive comments, comments drive reach.
- **Copyrighted music** in the video can get it muted and makes it ineligible for TikTok Creator Rewards. Buffer cannot attach a sound from TikTok's music library (its TikTok options are only title and labels).

Sources: virlo.ai/blog/storytime-ideas-for-tiktok · news.designrush.com/tiktok-series-fruit-love-island-ai-format-risk · c21media.net (Fruit Love Island, AI microdramas) · support.tiktok.com (Creator Rewards eligibility) · publer.com/help (trending sounds via third-party apps).

## Script rules

1. **Cold open (0–2.5 s):** the first line is the most shocking moment of this part, said as a flash-forward ("He planned a proposal. I brought his wife."), with a big overlay. No "Last time…" recaps.
2. **One turn every 8–10 s:** a new fact, a reveal or a decision. Cut every line that only describes.
3. **Dialogue over narration:** at least 3 spoken lines from other characters per part (their own Kokoro voices).
4. **Love thread:** every story has a romance or a love that was lost, even a mystery. Show it in looks and small gestures.
5. **A moral choice:** each part puts one choice on the table that reasonable people disagree about (forgive or leave, stay or go). Never hateful, never about real people or groups.
6. **Hard cliffhanger** on the last line; the end card says when the next part comes.
7. **Before producing a part, re-read it as a viewer** and fix the weakest two lines. Check: does second 1 make me stay? Would I comment?

**Since 2026-12-17 the videos carry no on-screen text** (no subtitles, overlays or end-card lines): the hook, turns and cliffhanger must work through voice-over and picture alone. Overlay columns in older scripts are ignored by the editor.

## Loop chain – the system for every voice-over (user's wish 2026-12-19, wins over the script rules above)

The user sent a reference video ("open and close loops"): *say something that makes people go "wait, what?", so they stay to find out. Then answer it – and that answer makes them go "wait, what, again?". Do that over and over and they physically can't leave.* Its example: "My brother went missing for two days." → "We found his car at the airport." → "He bought a one-way ticket to Vegas." → "To marry a girl he met that week." Every line answered something and gave you something new to wonder about.

**Rules for every line of every part:**
1. **Line 1 opens the biggest loop of the part:** a strange, concrete fact from the most shocking moment (flash-forward), not a question to the viewer. It stays open until the last third of the part.
2. **Every following line does two jobs:** it *closes* the question the line before raised, and it *opens* a new one. Test: after each line, write down the viewer's thought ("why?", "who?", "and then?"). No thought = cut or rewrite the line.
3. **Answers escalate and surprise:** never the expected answer; each answer is stranger or bigger than the last (missing → airport → one-way ticket → marrying a stranger).
4. **At most two loops open at once.** Close the oldest first. Never close a loop without opening a new one.
5. **Short and concrete:** 4–14 words per line, one new fact per line, numbers, places, objects, names. No mood or description lines ("Everything was perfect", "I was nervous") unless they open a question.
6. **Dialogue follows the same rule:** a spoken line must answer or open something.
7. **The last line closes the part's big loop with a twist that opens the next one** and leaves it open (cliffhanger). In the next part, line 1 is a new flash-forward loop; line 2 closes yesterday's cliffhanger.
8. **Story level:** each part is one big loop (its question is answered in the part's last third), and one season loop opened in Part 1 is only closed in the finale.
9. **Captions and titles only open loops** ("She found a photo of me with my ex."), they never give the answer.
10. **Final check:** read the voice-over alone, without pictures. If you would stop listening after any line, that line fails.

**Dialogue only, no narrator (user's wish 2026-12-19):** from plus-one, plain-hoodie and crowned on, there is no narrator voice. Every line is spoken by a character who is in the shot (or heard through a phone call, voice note, video, TV, radio or stage microphone), with that character's own Kokoro voice (`"voice"` on every segment in `spec.json`). The loop chain works through what the characters say to each other. Each clip prompt names who speaks ("Sofia speaks, lips moving, looking at Erik"). New stories are written the same way.

In the scripts, the dialogue version of each part is written as `**Speaker** (shot note): "line" → opens: question`. Only the quoted line goes into `spec.json`, with the speaker's voice.

## Caption rules

- Line 1: the hook in one sentence, plus 1–2 emojis.
- Then a **side-picking question** ("Team Ava or Team Julia? 👇", "Would you forgive him? 👇").
- Part number, follow line, AI note (Instagram), 4–5 hashtags. Add `#lovestory` to love-story parts.

## Motion rules (user: "more video, not just pictures with zoom")

- **Every shot is a Vivix clip** except inserts (phone screens, notes, clocks, photos). Target: at least 10 of ~12 shots are clips; stills ≤ 15 % of the running time.
- **Clip length = the shot's voice-over length**, rounded up, 5–10 s (Vivix `duration` 5–15). The editor slows a clip by up to 20 % when it is a bit short; never leave a frozen frame of more than 0.5 s.
- **Prompts describe action, not a picture:** who moves, how, what changes, and the camera ("she turns, takes two steps toward him, he reaches for her hand, she pulls back; slow handheld push-in, rain on the window"). End every clip prompt with "Keep the cinematic 3D animated film style. Natural motion, no morphing, no text."
- Vary the camera: push-in, dolly, orbit, tracking shot, over-the-shoulder. Avoid two static-looking clips in a row.
- Cost: 1080p is 10 credits per second. A 65 s part ≈ 60 s of clips = 600 + ~12 start frames × 16 = ~800 credits; 3 parts ≈ 2,400 per day.

## Sound rules (decided 2026-12-17)

- **No copyrighted or "trending" songs in the file** (muting, no Creator Rewards, and Buffer can't attach TikTok library sounds).
- Every story gets **its own OpenArt text-to-music track in a style that trends for its genre**: love/drama → slowed, emotional piano or R&B with soft beat ("sad slowed piano, heartbreak, TikTok emotional"); mystery → dark ambient pulse with low bass hits. Keep it at `music_volume` 0.14–0.18 under the voice.
- **Sound design matters on TikTok:** keep the clips' own sound (Vivix makes audio) as atmosphere; it gives footsteps, rain, phone buzzes.
- The posted sound becomes our own "original sound"; if a story takes off, others can reuse it.
