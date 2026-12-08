# Runbook: produce and publish one Reel, unattended

> PAUSED by the owner on 2026-12-08 («وقف النشر لحالك»). The scheduled run is disabled; a run that starts anyway stops
> at step 1 and publishes nothing. Only the owner can restart it.

Each scheduled run follows these steps exactly. The owner (Bashar) approved this process on
2026-10-17: 10 Reels a month, each on Instagram and YouTube Shorts, published directly at
6 PM Asia/Riyadh (8 PM until 2026-11-14; the owner moved it on 2026-11-15), with no per-clip review. The run starts
at 16:24. Read `CLAUDE.md` first; its rules always win.

Talk to the owner in Arabic. Report only what tools confirmed.

## 0. Setup

1. Attach and clone: `add_repo(owner="bashar2507-gethub", repo="reels-media", access="push")`, then
   `git clone --depth 1 https://github.com/bashar2507-gethub/reels-media /home/claude/reels-media`.
2. `cd /home/claude/reels-media && pip install -q --break-system-packages -r requirements.txt`.
3. Git identity for commits: `-c user.name="Claude" -c user.email="noreply@anthropic.com"`.

## 1. Guards (stop and report if any fails)

- Earlier runs: any plan item still `scheduled` was published by Metricool after its run ended.
  Read it with `getScheduledPosts` (its publish day) and record `published` with both public links,
  or `failed` with the provider status, before anything else. An item whose publish time is still in the
  future (status `PENDING`) stays `scheduled`.
- Quota: Metricool Free publishes 20 posts a month and a Reel on two networks counts as 2.
  Count this month's Reels in `content/plan.json` with status `published` (published_at in the
  current month, Asia/Riyadh). If 10 or more, stop: nothing to do this month.
- Duplicates: `getScheduledPosts(brandId="7461887", timezone="Asia/Riyadh")` for today and
  tomorrow. If a post for the chosen Reel already exists, do not create another.
- One Reel a day: if any plan item was published or scheduled for today (Asia/Riyadh), for example
  because the owner asked for an earlier post, stop: today's Reel is already out.
- Owner's chat Reel: if `manual_reel_date` in `content/plan.json` is today's date (Asia/Riyadh), stop and change
  nothing: the owner's chat is making today's Reel. End with one line saying so.

## 1b. Performance log (data loop, from 2026-11-15)

Every run, before picking the Reel (background: `docs/GROWTH.md`):
1. `getAnalyticsDataByMetrics(brandId="7461887", from=<45 days ago>T00:00:00+03:00, to=<today>T23:59:59+03:00,
   metrics=["IGRE02","IGRE06","IGRE23","IGRE11","IGRE10","IGRE07","IGRE21","IGRE12","IGRE24","IGRE28","IGRE30"])`.
   Save the result to `/tmp/ig_rows.json` and run `python scripts/perf_log.py --rows /tmp/ig_rows.json --write`.
   It refreshes `content/analytics/instagram_reels.json` and `content/analytics/summary.json`; commit both with the
   run. Metricool has no per-Short YouTube numbers for this channel; YouTube is judged in YouTube Studio.
2. When the number of published Reels is a multiple of 5, add a dated entry to `docs/LEARNINGS.md`: the summary by
   category, hook type, series and intro position, the best and worst Reel by skip rate and watch time, and at
   most two adjustments for the next five Reels (reorder the remaining `planned` items, prefer the hook types that
   hold best). Groups of fewer than 3 Reels are hints, not results. Never change an approved step (voice, pace, the
   intro, publish time, quota) from this data: propose it to the owner in the final message instead.

## 2. Pick the Reel

In `content/plan.json` take the first item whose status is `rendered` (already built: go to
step 7). Otherwise take the first `planned` item. Skip items with `"made_in"` (a dialogue Reel the owner makes in chat, such as r040):
leave them `planned` and take the next item. A `queued` item older than 2 hours whose
`reels/<id>/status.json` is missing has a stalled render: report it and take the next item.

A `rendered` item whose `reels/<id>/status.json` lists no AI images (`visuals.ai` is empty) gets
one re-render first, in case `HF_TOKEN` has been added since (step 6, "Re-render"). It costs no
credits because the narration is already in `content/audio/`. Publish whichever result passes.

Remakes (owner, 2026-11-15): an item with `remake_of` is a new version of an earlier Reel that did well. Make it like
any new item (steps 3-9: its own evidence file, a new script with the item's new hook, Blanket scenes, the current
voice, one narration take); never reuse the old video, narration or text. Start from
`content/evidence/<remake_of>.json`, but verify every source again. Step 9 ends with a reminder about the old posts.

## 3. Evidence

For each claim of the item, search PubMed or PubMed Central (WebSearch, then WebFetch the article
or a trusted record of it) and confirm title, authors, journal, year, DOI or PMID, design, size
and the finding itself. Seed sources in the plan are hints, not facts. Prefer systematic reviews,
meta-analyses, RCTs and guidelines. Drop or soften anything you cannot verify; if the topic
cannot be supported, set the item to `skipped` with a reason and take the next one.
Write `content/evidence/<id>.json` in the same shape as `content/evidence/r002.json`.

## 4. Script

Write `content/<id>.json` in the same shape as `content/r002.json`. The growth rules here come from the research
of 2026-11-15 (`docs/GROWTH.md`): the first 3 seconds, watch time and sends decide how far a Reel travels.
- 55 to 75 spoken Arabic words (the Jeddawi Echo voice reads that in about 31-42 s) in 6 to 8 scenes, so the picture
  changes about every 4-6 s. Scene 1 holds only the hook (style "title"); the last scene holds the call to action.
- Hook (scene 1): at most 8 words, heard from the first second, naming something concrete the viewer cares about: a
  number («كم مجموعة تحتاج العضلة أسبوعيًا؟»), a situation from their life («بدأت كرياتين ووزنك زاد؟»), a belief to
  test («هل تمارين البطن تحرق دهون البطن؟») or a choice («خفيف أم ثقيل: أيهما يبني عضلًا أكثر؟»). No abstract
  "why" openers and no filler («هل تعلم»، «في هذا المقطع»). The video must answer it: no clickbait. Record the
  hook in `"hook_type"` in the script and in the plan item: myth, how_many, versus, situation, mistake, number,
  yes_no or why; prefer the types that hold best in `content/analytics/summary.json`.
- Structure: hook, then the study and its surprising number (as an overlay), then one short turn that keeps attention
  in the middle («لكن المفاجأة…»، «والأهم…»), then a takeaway the viewer can use today (a number, a portion, a
  rule), then the call to action. Give the full answer in the second half, not in the first sentence.
- Worth sending: the takeaway is concrete and useful today, and the call to action names who to send it to
  («لصديق يتمرن معك»، «لمن يحاول خسارة الوزن»); on Instagram, sends are what reaches people who don't follow us.
- Angle: frame each topic for gym-goers (muscle, training, performance) where the evidence allows; muscle and
  training topics held viewers longer in our data.
- Series: when the plan item's `series` is not "none", add `"series_label": "<series> · <n>"` (n = 1 + the number of
  published items of that series); it shows small at the top of the video.
- Call to action (owner, 2026-11-15, with follow/subscribe added the same day): the last scene is one natural sentence
  of at most 14 spoken words. It always invites the viewer to follow, with a concrete reason, plus at most two of:
  like, comment with their experience or opinion, send to a friend. Rotate the two so each comes up regularly; the
  caption always carries the full set. Professional and tied to the video's value: no begging or pressure
  («لا تنسَ»), no "comment YES", no "tag three friends", no promises. «تابعنا» works for both Instagram and YouTube.
  For an item with `"template": "A"` (step 4b), saving the Reel («احفظ المقطع») may be one of the two (owner,
  2026-11-20, taking the 14 Nov Reel as a template); the follow invitation stays.
  Examples:
  «إذا أفادك، اضغط إعجاب وأرسله لصديق يتمرن معك، وتابعنا لحقيقة جديدة كل ثلاثة أيام.»
  «جرّبتها من قبل؟ شاركنا تجربتك في التعليقات، وتابعنا لحقائق اللياقة من الدراسات.»
  «أرسل المقطع لمن يحاول خسارة الوزن، وتابعنا للحلقة القادمة من خرافة أم حقيقة.»
  From 2026-11-22 (owner): every call to action carries the follow invitation plus at least one of «احفظ المقطع»,
  «أرسله لصاحبك» or «التفاصيل/المصادر في الكابشن», chosen by the kind of Reel: save for a guide or workout you use
  in the gym (the muscle series), send for a myth or a surprising fact (general topics), the caption when the Reel
  gives a number or a study that needs its details. Series episodes end with the item's `next_episode`. If the
  sentence would pass 14 words, use two short sentences in the last scene (at most 20 words in all). Bank to draw
  from and vary (do not copy the same line twice in a row):
  creatine/teaser: «جرّبت الكرياتين؟ قولنا في التعليقات، وتابعنا… المقطع الجاي بداية السلسلة!» ·
  «أرسله لصاحبك اللي خايف من الكرياتين، وتابعنا عشان السر اللي قلته لكم.»
  series intro: «تابعونا عشان ما تفوتك ولا عضلة، وأول حلقة عن الصدر مع بلانكت.» ·
  «احفظ المقطع، وقولنا أي عضلة تبيها أول. الجاي الصدر بتقديم بلانكت.»
  series episodes: «احفظ المقطع وجرّبه في تمرينك الجاي. المقطع الجاي عن <العضلة> بتقديم <الاسم>.» ·
  «أرسله لصاحبك اللي يتمرن معك. والجاي عن <العضلة> مع <الاسم>.» ·
  «وش الجهاز اللي تحبه لهالعضلة؟ علّق، وتابعنا: الجاي <العضلة> مع <الاسم>.» ·
  «إذا أفادك اضغط لايك، وتابعنا. المقطع الجاي عن <العضلة> بتقديم <الاسم>.» ·
  «جرّبها هالأسبوع وقولنا النتيجة. المقطع الجاي <العضلة> مع <الاسم>.»
  last episode: «خلصت السلسلة! احفظها كلها، وقولنا وش الموضوع الجاي اللي تبونه.»
  general topics: «كنت تصدّق هالخرافة؟ علّق بصراحة، وتابعنا لحقيقة جديدة كل ثلاثة أيام.» ·
  «أرسله لأكثر واحد يحتاجه بين أصحابك، وتابعنا لحقائق الجيم من الدراسات.» ·
  «المصادر كاملة في الكابشن. احفظه وتابعنا للحقيقة الجاية.»
- Naming the study (owner, 2026-11-22): when the narration cites a study, it says which one in a few spoken words
  (who or where and the year, for example «دراسة يابانية سنة ألفين وواحد وعشرين» or «مراجعة لعشرات الدراسات»), or says
  «والمصدر في الكابشن». The caption always lists the full sources (authors, journal, year).
- Hedge where the evidence is limited («قد»، «في دراسة»). No guarantees, no medical advice.
- Spell numbers as words in `say`; put the numeric form as an unspoken annotation in `show`,
  for example `واحد فاصلة ستة غرام (1.6 g/kg)`. `show` must contain exactly the spoken words plus
  annotations in parentheses and `|` caption breaks of at most 4 words.
- Figures: when a sentence gives a number or a calculation, add `overlay` to that sentence:
  `{"big": "70 × 1.6 = 112", "small": "غرام بروتين يوميًا لوزن 70 كغ", "from": "سبعون"}`.
  `big` holds only digits and symbols (shown left to right, large, in amber), `small` is one short
  Arabic line, and `from` is the spoken word at which it appears. Don't repeat the number as a
  bracketed annotation in `show`.
- (Superseded by step 5b, which puts the owner's character in every scene.) `image_style` per scene: `still_life` (objects and food, the default), `athlete` (a person
  training, face out of frame; for sentences about muscles or exercise) or `anatomy` (a 3D muscle
  illustration; for how muscles work). At most two scenes with a person per Reel.
- Each scene: `visual` = `<id>-s<n>`, `image_prompt` (English, one concrete object or still life,
  no people, no hands, no text, no screens with numbers; FLUX invents fake writing on labels, so
  avoid packaged products, jars with labels, books, signs and branded or engraved equipment), `fallback` (one of scale, flow, orbs,
  dumbbell, bookmark), `zoom` and `pan` like the existing scripts.
- `post`, one text per network (Metricool takes one call per network):
  - `caption` (Instagram): the first line is the hook with the topic's main keyword (Instagram search reads
    captions), then a short summary, takeaway bullets, the engagement block, short sources,
    «معلومات عامة للتثقيف، ولا تغني عن استشارة مختص.» (no AI-voice/images line, owner 2026-10-29; keep the platform
    AI labels isAiGenerated / isAiGeneratedContent), and 3 to 5 targeted hashtags (Instagram allows 5 at most).
  - `first_comment` (Instagram): the engagement question alone; it is posted as the account's first comment.
  - `youtube_title`: the main search keyword first, under 60 characters, a promise the video keeps.
  - `youtube_description`: two keyword-rich sentences on what the Short answers, the takeaway, the engagement block
    with the YouTube follow line, short sources, the health note, then exactly 3 hashtags related to the video
    (YouTube shows up to three above the title).
  - `youtube_tags` as before.
  The engagement block, three lines:
  `💬 <a concrete question about the topic>؟ شاركنا تجربتك أو رأيك في التعليقات.`
  `👍 إذا أفادك المقطع اضغط إعجاب، وأرسله لصديق يهمه الموضوع.`
  `➕ تابع الحساب لحقيقة جديدة عن اللياقة كل ثلاثة أيام.` (YouTube: `🔔 اشترك في القناة لحقيقة جديدة عن اللياقة كل ثلاثة أيام.`)
- Check it: `python3 -c` with `app.timeline.narration_text` and `build_timeline(script, EspeakTTS("ar", 210), tmp)`
  must run without errors and give 55 to 75 words, 6 to 8 scenes, a hook of at most 8 words and a call to action of
  at most 14.

## 4b. Templates and the affiliate line (owner, 2026-11-20)

The owner joined Amazon.sa Associates (tracking ID `uxoxufit-21`); his Instagram account is the only registered site.
The plan and its reasons are in the doc "UXOXU Affiliate Posting Plan" (https://claude.ai/artifact/DdfkEDvNHnEpqcR68NBxFj);
the settings are `affiliate` in `content/plan.json`, and each planned item has `template` and `affiliate`.
- Template: write the script in the pattern of the item's `template`. A follows the 14 Nov Reel (r012): a yes/no
  question about a daily habit, one or two trials with their numbers on screen, an honest limit, a "try this"
  takeaway. B follows the 17 Nov Reel (r014): a versus or myth question in its series, one trial with three or four
  numbers on screen, one turn, a takeaway with a number. These are patterns, not wording to copy; hook first (step 5a)
  and every rule in step 4 still apply.
  C (owner, 2026-11-22; the series «تمرين العضلة», r031-r039): one muscle per Reel as a short gym guide. Hook on that
  muscle; two or three of the item's `exercises`, each named with its machine or free weight and shown in its own
  scene; sets and reps with one overlay (for example `3 × 8–12`); how to pick the starting weight (a load that leaves
  about 2-3 repetitions in reserve at 12, then add a little once the top of the range is passed) with one overlay;
  the item's study as the turn, hedged to what it measured; weekly sets as the takeaway (about 10 per muscle over two
  sessions). Scenes follow the item's `characters`: Blanket and Marah demonstrate on the machines (step 5b). The item's
  `narrator` says who speaks (owner, 2026-11-22: the series alternates): `blanket` is his voice as always, `marah` is
  hers (step 5), written in her cheerful voice and in the feminine first person. Same word and scene limits as step 4.
  Machines only (owner, 2026-11-22): every exercise shown and named is on a gym machine or cable, never free weights;
  the item's `exercises` are already machine ones. The call to action always ends with the item's `next_episode`
  (for example «تابعونا، المقطع الجاي عن الظهر بتقديم مرح»), within the 14-word limit.
- Caption: only when `affiliate.live` is true, the item's `affiliate.caption_line` is set and the item is not on hold
  (`affiliate.hold` on the item, or a supplement while `affiliate.supplements_on_hold` is true), add after the takeaway
  bullets, each on its own line, the item's `caption_line` and then the plan's `affiliate.disclosure_caption`.
  Otherwise add nothing about products.
- Never: a product or a link in the narration, on screen or in `first_comment`; a URL in any caption; prices, star
  ratings or Amazon reviews; any wording that says or implies the study tested the product; anything about products
  in `youtube_description` while YouTube is not in `affiliate.registered_sites`.

## 5. Narration (ElevenLabs connector, about 1 credit per character)

0. Pronunciation (owner, 2026-11-29; the rule is in `app/pronunciation.py`): before any take, run
   `python scripts/check_pronunciation.py content/<id>.json` (and the dialogue spec for a dialogue Reel) and fix
   every line it prints. Always diacritised: «مَرَحْ», «قَاعِدَتِي», «تَسْتَخْدِم», «يَقِلّ», «زِد», «قِف», «وامشِ».
   Blanket's name is «Blanket» in the voice text and «بلانكت» in `show`. Never «العدّة» (→ «الحركة» or «التكرار»)
   or «الرجل» for the leg (→ «الأرجل»). Read the text once more for any other word the voice could read two ways
   and pick a clear word or add diacritics; the owner adds new words to the list.
1. `creative_create_flow(name="UXOXU Reel <id>")`.
2. `creative_generate_speech(flow_id, model_id="eleven_v4", voice_id="yXEnnEln9armDCyhkXcA",
   (or voice_id="FZeLZd39ejvLgzR2gY0t", Marah's «Nora S», when the item's `narrator` is `marah`; owner, 2026-11-22)
   A sentence marked `"whisper": true` in the script (owner, 2026-11-22, first r027: only a teaser or a secret is
   whispered, never the whole Reel) gets `[whispers] ` before it in the prompt only; the tag never goes into `say`
   or `show`, and the transcript check ignores it.
   generations_count=1, prompt=narration_text(script))`, with `[quickly] ` before every paragraph and
   `[quickly] [energetic] ` before the hook (owner, 2026-11-28: always the faster delivery; the tags never go into
   `say` or `show`, and the transcript check ignores them). One take only. Never call it again to
   retry: if it fails, stop and report.
3. Poll `creative_get_flow_run_status` until `all_completed`. Keep `generations[0].id` and
   `media[0].url` (a signed link that expires after 2 hours).
4. `creative_add_flow_asset_node(flow_id, modality="audio", generation_id=...)` returns the node
   to transcribe (it may be the speech node itself).
5. `creative_transcribe_audio(flow_id, model_id="eleven_scribe_v1", connect_from=[node])`, poll
   until done, and keep `transcripts[0].words_download_url` and `word_count`.
   The transcript must match the narration text; if words are missing or changed, stop and report.

## 5c. Marah's outro (owner, 2026-11-28)

Every Reel ends with `assets/outro/marah_outro.mp4` (about 6.4 s): the build appends it after the call to action with a
0.2 s crossfade (`app/intro.append`), and `status.json` records it under `outro`. So the narration's last scene is a
short save-and-follow line, and the script's `target_s` counts the outro. A script opts out only with
`"outro": false`. To change her line or picture, re-record one take, transcribe it to
`content/audio/marah/outro_cta_words.json`, and run `python scripts/build_marah_outro.py`.

## 5a. THE BLANKET EFFECT intro (from 2026-10-31)

Every Reel starts with the fixed 1.8 s intro `assets/intro/blanket_effect.mp4` (built once by
`scripts/build_intro.py`; never regenerate it per Reel). The render prepends it automatically and the Media Gate
checks the final file. Per Reel, choose only the transition into the first scene with `"intro_transition"` in the
script: `flash` (default), `zoom`, `circle`, `slide` or `fade`, matching the topic's first image. In step 7 take
`videoCoverMilliseconds` from `reels/<id>/status.json` `cover_at_seconds` × 1000 (it already includes the intro).

Hook first (owner approved 2026-11-15, the default from r014 on): the Reel opens on the hook question, then the
intro plays, then the rest (same total length; the cover frame stays on the hook, so `cover_at_seconds` 1.2 is
right). About two thirds of Instagram viewers left in the first 3 seconds while the 1.8 s intro filled them. Set
`"intro_position": "after_hook"` in every script so the choice is visible; `"start"` (intro first) is only for a
re-render of an older Reel. The performance log compares the two by `intro`.

MARAH MOMENT (owner, 2026-11-26): in a Reel whose plan item has `"narrator": "marah"`, set `"intro": "marah"` in the
script. The renderer then opens with `assets/intro/marah_moment.mp4` (1.4 s: Marah pops in with her raised finger,
says «لحظة لحظة!», a pink ring and twinkles, no name tag) and skips THE BLANKET EFFECT. Her catchphrase is the start of
the hook, so the script's first sentence is the hook question itself, without repeating «لحظة». Never rebuild or
re-record it per Reel: it is one take, reused (`scripts/build_marah_intro.py` rebuilds the same file).

## 5b. Scene images with the owner's character (from 2026-10-24)

Every scene shows "The Blanket" (read `assets/characters/blanket/README.md`); Marah joins when the owner asks or a
study is on women. Poses follow `docs/CHARACTERS.md`: Blanket calm, minimal and deliberate, never exaggerated or
childish; Marah expressive, dynamic and curious. For Marah use `assets/characters/marah/move_<exercise>.png` or
`pose_<name>.png` (list in `assets/characters/marah/README.md`), otherwise `assets/characters/marah/reference_front.png`,
or `images/refs/female_front_dark_headroom.png` for a scene with an overlay, and describe her as in that README. Before step 6:

1. Write `images/queue/<id>-char.json`: `{"purpose", "width": 720, "height": 1280, "character": "The Blanket: a gray
   faceless muscular humanoid with a smooth oval head and two round glowing white eyes, the face blank apart from the
   eyes (no mouth, no nose), a navy baseball cap with the letter B, a silver whistle on a black cord, khaki cargo
   shorts", "images": [{"key": "s<n>", "reference": "<ref>", "prompt": "<what he does in this scene>"}]}`.
   `<ref>` is `assets/characters/blanket/move_<exercise>.png` when the scene shows that exercise,
   `reference_anatomy.png` when the sentence names specific muscles (ask for the named muscles to glow amber and for
   every label to be removed), otherwise `images/refs/blanket_front_dark.png` (the owner's front reference on the
   series' dark background). For a scene whose sentence has an overlay, use `images/refs/blanket_front_dark_headroom.png`
   (him smaller and lower) and add to the prompt "He stays small in the frame, in the lower half of the picture, with
   plain dark empty space above his head", so the figure never covers his face. Props must be plain and unmarked.
   Scene 1 makes the hook visible: the object or situation the question is about (a scale, a plate, a barbell), so
   the first frame already says what the video is about.
2. Commit and push; the "Generate Images" workflow writes `images/<id>-char/` and `status.json` (poll as in step 6.3).
3. Look at every image with Read. Each needs: the B cap, a blank face apart from the eyes, no labels, arrows, numbers
   or other text, natural hands and limbs. Regenerate a failed image once with a clearer prompt (new job file
   `images/queue/<id>-char-s<n>.json`, then copy the result over); after a second failure use `reference_front.png`
   with a simple standing pose.
4. In the script, give each scene `"image_file": "images/<id>-char/s<n>.jpg"` (no `image_prompt`) and every overlay
   `"y": 330` so figures sit above his head.
5. Exercise images (owner, 2026-11-29): only correct form, because a wrong movement on screen teaches the viewer
   the wrong thing. For back exercises the character is drawn from behind (rear three-quarter view), her or his
   back to the viewer and the face not shown, so the working muscles are what you see (reference: the owner's
   photo IMG_3480, Magnific `huzSlpVvqL`). Start and end frames of one exercise share the machine, camera and
   scene, so a video model can move between them.
6. Moving exercises (owner, 2026-11-30, first r031): an exercise scene may add `"video_file": "assets/clips/<id>_<name>.mp4"`,
   a 5 s Kling 2.5 Turbo clip (ElevenLabs, about 2,121 credits) from the start frame to the end frame of the movement,
   9:16, static camera. The renderer plays it as repetitions over the whole scene: forward at 2x, back at 1.25x
   (`app/motion.py prepare_rep_loop`). Captions, narration, timing and the other scenes do not change. Keep the
   clip in the repo through the Fetch Audio workflow before its signed link expires.

## 6. Render (GitHub Actions)

1. Write `queue/<id>.json`: `{"reel_id", "script", "narration": {"url", "words_url", "voice":
   "Jeddawi Echo", "voice_id", "model_id": "eleven_v4", "language_code": "ar", "generation_id",
   "timing_source": "ElevenLabs eleven_scribe_v1 transcription", "generated_on"}}`. Copy the two
   signed links exactly; each signature is 512 hex characters.
2. Set the plan item to `queued`, commit queue, script, evidence and plan, and push to `main`.
   The push starts the "Render Reel" workflow.
3. Poll every 30 s, up to 30 minutes: `git pull -q --rebase origin main`, then look for
   `reels/<id>/status.json`.
4. `passed: false`: set the item to `failed` with the reason from `error` or `failed_checks`,
   commit, update the library page (step 9) and stop. Nothing unchecked is ever posted.
5. `passed: true`: set the item to `rendered`. The commit that added the video is
   `git log -1 --format=%H -- <status.video>`; the media link is
   `https://cdn.jsdelivr.net/gh/bashar2507-gethub/reels-media@<commit>/<status.video>`.

Visual check (after every passing render): pull, then take one frame from the middle of each
scene (`ffmpeg -v error -ss <seconds> -i <status.video> -frames:v 1 -vf scale=360:-1 <png>`) and
look at each with Read. Every frame needs: no invented writing, no visible face, natural hands and
anatomy, legible captions and figures. If a scene fails, rewrite its `image_prompt` (or change its
`image_style`) in `queue/<id>.json` and re-render; this costs images only. After two failed tries,
delete that scene's `image_prompt` so it uses its procedural `fallback`.

Re-render: `git rm -r -q reels/<id>`, set `"rerender_requested": "<UTC time>"` in
`queue/<id>.json`, commit and push, then poll as in 3. The job reuses
`content/audio/<id>_narration.mp3` and its words file, so the expired signed links don't matter.

## 7. Publish (Metricool connector)

Time: 18:00 Asia/Riyadh today (the owner moved it from 20:00 on 2026-11-15, so it is out before evening gym
hours), or now + 10 minutes if that has passed. Two calls with the same
time and media, one per network, each with its own text: Instagram gets the caption, the cover frame and a first
comment (YouTube rejects a custom cover unless the channel is verified). Shared `info` fields:

```
"autoPublish": true, "draft": false, "descendants": [],
"hasNotReadNotes": false, "media": ["<jsDelivr link>"], "mediaAltText": [],
"publicationDate": {"dateTime": "<YYYY-MM-DDTHH:MM:00>", "timezone": "Asia/Riyadh"},
"shortener": false, "smartLinkData": {"ids": []}
```

1. Instagram: add `"providers": [{"network": "instagram"}]`, `"text": "<post.caption>"`,
   `"firstCommentText": "<post.first_comment>"`, `"videoCoverMilliseconds": <cover_at_seconds × 1000>` and
   `"instagramData": {"type": "REEL", "showReelOnFeed": true, "isAiGenerated": true}`.
2. YouTube: add `"providers": [{"network": "youtube"}]`, `"text": "<post.youtube_description, or post.caption when a
   script has none>"`, `"firstCommentText": ""` and
   `"youtubeData": {"title": "<post.youtube_title>", "type": "short", "privacy": "public",
   "tags": <post.youtube_tags>, "category": "EDUCATION", "madeForKids": false, "isAiGeneratedContent": true}`
   (no cover fields).

`createScheduledPost(blogId="7461887", date="<YYYY-MM-DDTHH:MM:00+03:00>", info=<fields above>)`.
If a call errors, check `getScheduledPosts` before trying again, so no duplicate is created.

## 8. Verify

1. `getScheduledPosts` must show both posts `PENDING`. Set the plan item to `scheduled` with
   `metricool_post_ids` {instagram, youtube} and the publish time, commit and push.
2. If the publish time is within 90 minutes (the run starts about 95 minutes before 18:00), wait until 5 minutes after it (an `until` loop on
   the clock), then read it again: each provider must be `PUBLISHED` with a `publicUrl`. Anything
   else is a failure to report, not a success. If it is further away, end the run here; the next
   run records the outcome (step 1).

## 9. Record

1. Plan item: status `published`, `published_at`, `links` {instagram, youtube}, `metricool_post_id`.
   Copy the same into `content/<id>.json` under `post.published`. Commit and push.
2. Library page `https://claude.ai/artifact/3xktcPAsz3jeNUW2fuudKo`: `Artifact` read it once, upload the
   video and cover as assets (`Artifact` publish with `url`, `asset: true`, `file_paths`), then
   `ArtifactData set` collection `reels`, doc `<id>` in the same shape as doc `poc1` (status
   `published`, `links`, `publishedAt`, asset ids, caption, sources, checks, wpm, durationS).
3. Final message (Arabic): the topic, both links, the checks result, and any problem. For an item with
   `remake_of`, end with a reminder for the owner, with both old links from that item: archive the old Instagram
   Reel (⋯ ثم «أرشفة») and set the old Short to «غير مدرج» in YouTube Studio. Claude never deletes or archives a
   published post; the owner does.
   When the caption carried a product line (step 4b), remind the owner to share the Reel to his Story with a link
   sticker for that product and the Story disclosure from the plan doc, and to put the link in bio slot 5 when the
   item's `affiliate.spot` is "bio 5".
4. Monthly snapshot (first run of each month): add to the final message Instagram followers and the month's Reel views
   and reach (from the performance log), YouTube subscribers and views (Metricool), and ask the owner for his
   Associates clicks, ordered items and earnings (Claude cannot sign in there). Name any milestone reached: about 500
   Instagram followers (Amazon's usual bar for social pages); YouTube about 500 subscribers or Instagram near 1,000
   (reapply to the Influencer Program); 3 qualifying sales are due within 180 days of sign-up (around mid-May 2027).
   Save the snapshot in `content/analytics/monthly.json`, one entry per month.
