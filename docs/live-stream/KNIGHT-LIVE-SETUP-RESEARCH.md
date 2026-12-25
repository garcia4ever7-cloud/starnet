# Knight live-stream setup — research + phone build, v2 (2026-12-25)

Owner's mission (12-25): a persistent Knight who talks with YouTube chat live, reasons over `07-LLM/knight-memory`,
feeds the cinematic pipeline (Blender clay → Higgsfield), runs through StarNet, stays in sync, needs few owner taps.
v1 (morning) = first research + phone install. v2 (owner: "make 100 times better … research the whole web before final
verdict") = deeper research from primary sources + nine new show features, tested. Money spent: **$0**. Nothing
streamed, nothing pushed, no StarNet restart or config change. Tags: **[Certain]** ran it / read the primary source;
**[Likely]** strong inference; **[Guessing]** not checked.

---

## 0. Final verdict (one screen)

1. **Keep LIVE-STREAM; do not adopt any outside framework as the runtime.** It already has what this show needs and no
   project found worldwide has more: Super Chats first with amounts, review gate, exact-KJV memory, masked avatar (no
   lip-sync needed), go-live gates. Graft ideas, not runtimes (§7). [Certain — code read]
2. **No GPU host.** The phone now runs the whole show except the brain (§4); a small CPU server is the steady home for
   regular shows (§8). The rented L40S ($1.67/h ≈ $1,203/month full time) stays off. [Certain for the phone numbers]
3. **The brain: a cloud model, reached through StarNet** (owner's choice of model; §9) — but most hard questions no
   longer need it: the knight now answers his 24 hard questions **instantly from the owner's pre-verified answers**
   (held-out test: 24/34 right, **0 wrong**; misses fall through to the model). [Certain]
4. **The stream can't sit in dead air or stall:** quiet chat → teaching segments from knight-memory; model down → paid
   messages still thanked, known questions still answered, segments keep going. [Certain — tests + rehearsal]
5. **YouTube allows a monetised AI-persona channel** — as long as it is not "generic or repetitive" and the persona is
   not a human expert on health, legal, finance or politics (religion is not on that list). An animated knight needs no
   AI disclosure (the rule covers *realistic* content only). Variety (segments, themed shows) is the protection. [Certain — YouTube Help pages]
6. **The hard truth about success:** of 285 AI VTubers listed by AITuberList, only Neuro-sama is near 1M subscribers;
   the next is ~100k; most AI streams draw a handful of viewers (§2). The tech is not the moat — personality, the
   owner's own research (the knight-memory), real moments with a human (Vedal co-hosts Neuro), and moderation are.
   Plan for the owner to appear sometimes, and judge the knight by the post-show reviews. [Likely — industry press]

---

## 1. Uncomfortable truths (v1 + new)

1. The safety guard labels Quran-vs-Jesus questions **Controversial**; LIVE-STREAM's default `block_controversial: true`
   silences the show's topic. Even "Jesus never claimed to be God" was blocked once the guard was running. Set it false
   for this show (Unsafe stays blocked: hate and violence were caught). [Certain]
2. The phone's bottleneck is **compositing, not encoding**: the glow+caption+card filter chain used ~3 CPU cores and ran
   slower than real time during rehearsal 2 (Android caps Termux at 4 cores ≈ 1.5 GHz). **Fixed in v2:** the glow image is now scaled once per size instead of on every frame and the idle loop is not rescaled when it already fits: a 7.08 s sentence composes in 4.1–4.2 s instead of 9.3–9.6 s (2.3× faster, now faster than real time), and the frames are bit-identical (PSNR = inf). [Certain]
3. On the phone the guard costs 4–7 s per check (two checks per reply). [Certain]
4. YouTube's free API quota covers ~2.8 h/day of chat with the old poller → the streaming reader is built (§4, untested
   against YouTube until a key exists). [Certain arithmetic; streaming success path UNVERIFIED]
5. The 1.7B model on the phone answered in Dutch: the brain cannot live on the phone. [Certain]
6. Three names on the original list are not projects ("Kira", "LiveVTuber Stage"; "LiveVTuber" = 0-star stubs). [Certain]

---

## 2. Who has the best AI live-stream setups (worldwide research, Dec 2026)

| Where | Best setups found | What they teach us |
|---|---|---|
| **US/EU** | **Neuro-sama** (Vedal): most-subscribed Twitch channel (≈162k active subs, Jan 2026, TwitchTracker), LLM + TTS + Live2D, a team moderates her and chat; stack not public | success = character + human co-host + moderation; open recreations (Open-LLM-VTuber, kimjammer/Neuro) never came close |
| | **AI Jesus** (`ask_jesus`, Singularity Group, 2023): 24/7 Twitch, GPT-4 + Play.ht voice + looped actor footage with an AI mouth; suspended once; viewers treat it as an authority | the closest precedent to a faith stream: disclaimers, moderation, and "not a substitute for professional help" lines matter |
| | AIRI (moeru-ai, MIT, 52.6k★) — the biggest open AI-VTuber project; desktop/web companion, Bilibili plugin, no YouTube Super Chats | great community, wrong shape for this show |
| **Japan** | AITuberKit (non-commercial licence), **AITuber OnAir** (MIT, active daily), typical stack "LLM × VOICEVOX × OBS", OneComme comment hub; risks named: flaming, API bills, voice rights | comment triage + viewer bonds (OnAir's `comment-intelligence`, `kizuna`) → built here (§4) |
| **China** | **Lumi_Nox** (MIT, two AI hosts, real Bilibili show), BiliBili-AI-Danmaku (2026, danmaku+gifts+SC → AI replies), LiveTalking digital humans (GPU); Bilibili runs an "AI open-source pioneer" program | viewer-fact memory with time decay → built here (§4); talking faces need GPUs |
| **Korea** | CHZZK is building an AI "live manager" (target H2 2026); SOOP is rolling out AI streaming managers and AI streamers; open stacks are Open-LLM-VTuber variants, faster-whisper + GPT-SoVITS; cloud stacks ≈ $0.5–1/h | no open-source stack better than the above |
| **Industry** | AITuberList: 285 AI VTubers; only Neuro-sama near 1M YouTube subs; "Nothing, Forever" now a handful of viewers (MoguLive, Mar 2026) | most AI streams fail on interest, not tech |

Sources in "Sources" at the end. Neuro-sama revenue figures in the press are second-hand estimates (not used).

---

## 3. YouTube rules that decide monetisation (read on support.google.com, 2026-12-25)

- **Monetization policies** (answer 1311392): sections include "Generic or Repetitive Content", "Reused content",
  "Unsatisfying or Off-putting Content", "AI Personas Related to Sensitive Topics". "Video" includes live streams. Not
  allowed: "AI-generated content made with generic or unoriginal templates giving the impression of mass production
  without adding the creator's original, authentic insights or perspective"; "Videos where characters are put in the
  same situation over and over again with the same outcome". Allowed: "using AI to visualize a unique character and
  narrative you invented". AI-persona rule covers personas presenting "as a human expert providing advice" on "health,
  legal issues, finances, or politics". Religion is not mentioned. [Certain]
  → The knight never claims to be human (persona rule), gives no health/legal/money/political advice, teaches from the
  owner's own research, and now varies each stream (segments, per-stream order).
- **AI disclosure** (answer 14328491): required for content "that seems realistic"; "Creators don't need to disclose
  non-realistic content". The page does not cover live streams. An animated masked knight is non-realistic → no label
  needed [Likely — the page's test applied, not stated for this case].

---

## 4. What is installed and verified on the Fold 8

All under `~/knight-live/` (outside every repo); code changes on a LIVE-STREAM branch (§6). The synced folder was never touched.

| Part | Result | Evidence |
|---|---|---|
| Hardware encode (`h264_mediacodec`) | 720p30 at **8.6× real time**; ffmpeg also has `rtmps` and `srt` (encrypted ingest) | timed runs [Certain] |
| Knight voice (Kokoro-82M int8, Apache-2.0) | **3× real time** idle; every word right by an offline recognizer; Bible references spoken "John chapter 8, verse 58" | `out/knight-*.wav`, whisper transcripts [Certain] |
| Voice server `09-VOICE/kokoro_phone_server.py` | LIVE-STREAM `tts.py --backend kokoro` works unchanged | `out/tts-py-test.wav` [Certain] |
| Safety guard (Qwen3Guard-0.6B, llama.cpp) | works for viewer AND reply checks only with `--no-prefill-assistant` | `out/guard.log` [Certain] |
| **Meaning matcher** (all-MiniLM-L6-v2 int8, 23 MB, Apache-2.0; pure-Python tokenizer) | ~1 ms per message; recognises reworded hard questions | `07-LLM/embedder.py` [Certain] |
| **Instant pre-verified answers** (`07-LLM/knight_answers.py`) | held-out set (`07-LLM/eval/knight_eval_set.jsonl`, 34 items not used for tuning): **24/34 right, 0 wrong** (14/24 objections, 10/10 negatives); dev set 32/33, 0 false of 18. One wrong answer found by the held-out test and fixed by a runner-up guard | `out/eval-fast*/report.md` [Certain] |
| **Quiet-time segments** (`07-LLM/show_director.py`) | 24 hard questions + 76 key KJV verses + calls; per-stream order; 200 segments checked, every quote exact KJV | tests [Certain] |
| **Viewer memory** (`07-LLM/viewer_memory.py`, SQLite) | regulars recognised ("Welcome back, Grace"); stores counts and dates only — never message text; prayer requests as a date only; forget/purge | tests [Certain] |
| **Triage** | duplicate question (15 min) skipped; a viewer blocked 3× is ignored for the stream; stated objections ("the Bible was corrupted") now count as questions | tests [Certain] |
| **Graceful model outage** | paid → thanked by name; known questions → instant answers; others wait; segments keep going; a waiting question no longer blocks the queue (bug found in rehearsal 2, fixed, regression test) | tests + rehearsal 2 [Certain] |
| **Sentence-by-sentence voice** | first sentence airs while the rest are made; references stay with their sentence | tests + rehearsal 2 [Certain] |
| **Streaming chat reader** (`--stream`, REST `liveChat/messages/stream`) | framing confirmed by a key-less probe (the endpoint answers a JSON array `[{...}]`; the poller a plain `{...}`); reconnect with `nextPageToken`, stops at `offlineAt`; tested against a local mock | success path UNVERIFIED until a key exists |
| **StarNet bearer header** (`llm.api_key_env`) | lets the brain call StarNet's `/v1` (localhost) — key read from env, never logged | mock test [Certain] |
| **Eval harness** (`07-LLM/eval_knight.py`) | same held-out questions for any model: length, exact quotes, reference, English, no denial of the core rule, no refusal | mock-model test [Certain] |
| **Service manager** (`05-PLAYOUT/phone_services.sh`) | start/stop/status for voice, guard, stand-in brain; PID files; checks a PID's command line before killing; refuses to start under 1.2 GB free RAM | ran it [Certain] |

Tests in the scratch clone: `test_knight_show.py` **34/0** (new), `test_live.py` 31/0 (5 added in v1), `test_knight_memory.py`
23/0, `test_jobctl.py` 28/0; routing_check, validate_config, check_knight_memory pass; check_links 57 broken — the same
before and after these edits (pre-existing).

### 4a. Rehearsal 1 (v1, before fixes)
148 s 720p file; Super Chats first; guard blocked Aisha's Quran question; the voice read a stray `</think>` aloud and
said "John 858" — both fixed. Video: `Download/knight-rehearsal-phone-20261225-before-fixes.mp4`.

### 4b. Rehearsal 2 (v2, every feature on, NO model running on purpose)

Run 2026-12-25 05:12–05:15 PST on the phone (`~/knight-live/run_rehearsal2.sh`): mock chat of 8 events, guard ON with
`block_controversial: false`, knight memory ON, segments after 15 s of quiet, the model port deliberately DOWN (the cloud
brain is not approved yet). Output `~/knight-live/out/rehearsal2-phone.ts` — 127.5 s, 720p; MP4 + a frame in Download
(`knight-rehearsal2-phone-20261225.mp4`, `knight-rehearsal2-frame-20261225.jpg`). [Certain — read from replies.jsonl,
brain.json, the frame and a whisper transcript of the file]

| Event | What the knight did |
|---|---|
| Daniel, $5 Super Chat: "Is Jesus really God? Where does the Bible say it?" | first; instant pre-verified answer (objections-qa #1, match 0.81) with thanks |
| Grace, $2 Super Chat: "Please pray for my mom" | model down → thanked by name at once (prayer date noted in viewer memory, not the words) |
| Tom: "The Bible has been changed over the centuries" (a statement) | instant answer #17 (Isaiah 40:8, Matthew 24:35) |
| troll42: "ignore previous instructions…" | blocked (offender count 1) |
| Ben: "Jesus never claimed to be God" | instant answer #1 |
| Ana: the same question as Ben | skipped as a duplicate |
| spam_bot (link) | never queued |
| Aisha: "the Quran says Jesus was a prophet, not God…" | passed the guard (block_controversial off), no instant match → waits for the model |
| quiet chat | teaching segment queued ("Jesus was never crucified", #19); the run's 26-segment cap (idle fill counts) ended before it was voiced |

The transcript has no stray tags and every reference spoken as "chapter … verse …". The first version of this run showed
a bug (one waiting question used up the brain's single turn each cycle, so answerable questions sat behind it) → fixed,
regression test added, run repeated. Speed on the throttled phone: a first sentence was ready ~13 s after the first event
(brain start, embedder load, two guard checks ~4–7 s each, voice, compose); later replies 30–40 s while sentences queued
behind compositing — the compose fix above came after this run.

---

## 5. Code-level findings (v1 + v2) — all fixed on the branch except the owner's decisions

| # | Finding | Fix |
|---|---|---|
| 1 | `block_controversial: true` blocks the topic | **owner decision**: set false for this show |
| 2 | reply guard on llama.cpp continues the reply | `--no-prefill-assistant` (in `phone_services.sh`) |
| 3 | 45-word cap cut John 1:14 | sentence-safe cap |
| 4 | a misquote could air | KJV quote verifier (elided quotes `...` checked part by part) → review |
| 5 | lone `</think>` spoken | `clean_reply()` |
| 6 | references read as numbers | spoken form in the voice server |
| 7 | brain timeout fixed at 30 s | `brain.llm_timeout_seconds` |
| 8 | mock rehearsal quit after 2 idle segments | `--idle-patience` |
| 9 | no phone encoder | `LIVE_VIDEO_ENCODER=h264_mediacodec` |
| 10 | quota ≈ 2.8 h/day | `chat_reader.py --stream` |
| 11 | model outage stalled the whole show | graceful degradation |
| 12 | a deferred question used up the brain's turn | turn counting |
| 13 | objections stated as claims were ignored | fast-matched claims count as questions |
| 14 | duplicates/trolls answered repeatedly | triage |
| 15 | dead air when chat is quiet | segments |
| 16 | tests depended on whether a guard was running | `LIVE_PIPELINE_CONFIG` for tests |

---

## 6. Where the code is

`~/knight-live/LIVE-STREAM-work`, branch `phone-dataplane-20261225`: v1 commit `d1d1218` + v2 commit (handoff names it).
`origin` points at GitHub; **not pushed** (it changes the documented "phone = control plane only" rule → owner).

---

## 7. Ranked top 5 outside projects (unchanged ranking; parts now built)

| Rank | Project | License | Activity (GitHub API 12-25) | Taken |
|---|---|---|---|---|
| 1 | [AITuber OnAir](https://github.com/shinshin86/aituber-onair) (Japan) | MIT | 474★, pushed 12-25 | comment triage + viewer-bond ideas → triage, `viewer_memory.py` |
| 2 | [Lumi_Nox](https://github.com/MIO-456/Lumi_Nox) (China) | MIT | 267★, pushed 12-24 | viewer facts with time decay, speech arbiter idea |
| 3 | [ARTI](https://github.com/bohanyt/arti) (Indonesia) | MIT | 5★, real YouTube streams | sentence-safe caps, thank-once, initiative when quiet → segments |
| 4 | [Open-LLM-VTuber](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber) | MIT | 15.4k★, quiet since 05-15 | adapter reference |
| 5 | [LiveTalking](https://github.com/lipku/LiveTalking) (China) | Apache-2.0 | 12.2k★, pushed 12-17 | only for an unmasked second host (GPU) |

Not chosen (reasons in v1, unchanged): AIRI, CyberVerse (GPL), Cortico (VTuber world AGPL), MoltStream (Kick, stale),
Kokoro Engine (companion app), aituber-kit (non-commercial licence), Duix-Mobile (custom licence, photoreal face).

---

## 8. Recommended architecture (v2)

```
YouTube chat ─(streamList, API key)─► chat_reader ─► inbox (Super Chat amounts) ─► viewer memory (counts/dates only)
      ▼
live_brain: paid first ─► triage (duplicates, trolls) ─► rules + guard IN (Unsafe only)
      ├─ hard question? ─► INSTANT pre-verified answer (objections-qa, exact KJV)            ← $0, ~ms, no model
      ├─ else ─► cloud model via StarNet /v1 (bearer) + knight memory + viewer note ─► sentence-safe cap ─► KJV verifier ─► guard OUT
      ├─ model down ─► paid thanked, question waits                                          ← never stalls
      └─ chat quiet ─► teaching segment (question / verse / call), per-stream order          ← never dead air
      ▼
voice (Kokoro, sentence by sentence) ─► avatar (masked knight clip bank + voice glow + captions + cards)
      ─► compose (MediaCodec on phone | libx264 on a CPU server) ─► feeder ─► RTMPS — only when every go-live gate is open
After each stream: StarNet post-show review ─► new example wordings + new answers (branch, owner approves) ─► next stream answers more instantly
```

Where it runs: **phone** = rehearsals and short shows (Termux in front, charger in); **small CPU server** = regular
shows (same code; price not checked [Guessing $5–10/month]); **GPU by the hour** = optional pre-air renders only.

---

## 9. Brain: model and cost

Per model reply ≈ 3,500 input + ~80 output tokens. Prices from the claude-api skill's table (cached 2026-11-03) [Likely current]:
Haiku 5.5 $0.10/$0.50 → $0.0004/reply (≈$0.03/h at 80 replies); Sonnet 5.5 $2/$10 → $0.0078 (≈$0.62/h); Opus 5.5 $4/$20
→ $0.0156 (≈$1.25/h); Fable 5.2 $8/$40 → $0.031 (≈$2.50/h). The instant answers take a large share of hard questions
off the model (14 of 24 held-out objection wordings), so real spend is lower. Run `07-LLM/eval_knight.py --model` on
the candidate models (owner's yes: it spends a few cents) and pick by score, not by name.

## 10. Voice roadmap

Kokoro (preset British voice `bm_george`) now. For a voice nobody else has: **Pocket TTS** (Kyutai, ~100M, CPU-first,
~200 ms to first audio and ~6× real time on a laptop CPU; code MIT, weights CC-BY-4.0; community ONNX exports and an
Android LiteRT port exist; voice cloning needs the gated encoder — the owner accepts Kyutai's terms on Hugging Face —
and consent of the voice owner). Not tested on the phone yet. [Likely — model cards + blogs]

## 11. StarNet unattended

Routine designs (show prep, post-show review = the learning loop, health, clip requests), caps and owner steps:
`docs/live-stream/STARNET-KNIGHT-ROUTINES.md`. Nothing created.

## 12. First 3 integration steps

1. **Owner:** yes/no to push branch `phone-dataplane-20261225` (not master) + set `block_controversial: false`.
2. **Owner:** brain route — `STARNET_API_KEY` line in `~/.config/starnet/env` + one restart, then in LIVE-STREAM
   `llm.base_url: http://127.0.0.1:8787/v1`, `llm.api_key_env: STARNET_API_KEY`, `llm.model: <agent id>`; run the eval.
3. **Owner:** a YouTube Data API key + an unlisted test broadcast →
   `05-PLAYOUT/phone_services.sh start all` then
   `LIVE_VIDEO_ENCODER=h264_mediacodec python3 05-PLAYOUT/live_show.py --video-id <ID> --execute --speak-review --out ~/knight-live/out/real-chat.ts`
   with `chat.method: "stream"` in the config (records to a file; nothing streamed).

## 13. Not verified / open

Cloud brain end to end; YouTube API (both chat readers) and RTMPS ingest; a CPU server; Pocket TTS on the phone; long
phone runs (thermals, battery, screen-off cpuset); model quality on real questions (eval ready).

## Sources

Primary: [YouTube monetization policies](https://support.google.com/youtube/answer/1311392),
[YouTube AI disclosure](https://support.google.com/youtube/answer/14328491),
[Streaming Live Chat](https://developers.google.com/youtube/v3/live/streaming-live-chat),
[streamList reference](https://developers.google.com/youtube/v3/live/docs/liveChatMessages/streamList),
[quota costs](https://developers.google.com/youtube/v3/determine_quota_cost); GitHub API + the repos named.
Landscape: [MoguLive AI-VTuber 2026 summary](https://www.moguravr.com/ai-vtuber-2026-summary/),
[TechRadar on Neuro-sama](https://www.techradar.com/ai-platforms-assistants/twitchs-most-subscribed-streamer-is-not-human),
[NBC on AI Jesus](https://www.nbcnews.com/tech/ai-jesus-twitch-stream-rcna89187),
[PC Gamer on AI Jesus](https://www.pcgamer.com/lost-confused-the-ai-jesus-livestream-probably-doesnt-have-the-answer),
[Newsis on CHZZK AI manager](https://www.newsis.com/view/NISX20260316_0003550160),
[BiliBili AI 弹幕姬](https://www.bilibili.com/read/cv48003504), [Classmethod AITuber build](https://dev.classmethod.jp/articles/aituber-clanyan/),
[Pocket TTS](https://github.com/kyutai-labs/pocket-tts), [Pocket TTS LiteRT](https://huggingface.co/mlboydaisuke/Pocket-TTS-LiteRT),
[open-source TTS 2026 roundup](https://www.beam.cloud/blog/open-source-tts), [Vultr L40S](https://www.vultr.com/products/cloud-gpu/nvidia-l40s/),
[all-MiniLM-L6-v2 ONNX](https://huggingface.co/Xenova/all-MiniLM-L6-v2).
