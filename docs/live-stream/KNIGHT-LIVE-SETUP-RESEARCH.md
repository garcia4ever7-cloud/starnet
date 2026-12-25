# Knight live-stream setup — deep research + phone build (2026-12-25)

Owner's mission (12-25): a persistent Knight who talks with YouTube chat live, reasons over `07-LLM/knight-memory`,
feeds the cinematic pipeline (Blender clay → Higgsfield), runs through StarNet, stays in sync, needs few owner taps.
Research + install + verify session by Claude Code on the Fold 8 (Termux). Money spent: **$0**. Nothing streamed, nothing
pushed, no StarNet restart, no StarNet config change. Tags: **[Certain]** = ran it here and read the output;
**[Likely]** = strong inference; **[Guessing]** = not checked.

---

## 1. The uncomfortable truths first

1. **Do not replace LIVE-STREAM with any framework on your list.** None of them beats what the repo already has for
   *this* show: YouTube Super Chats first (with amounts), review gate, knight memory with exact KJV, a masked-knight avatar
   that needs no lip-sync, and go-live gates. The best outside projects are parts bins, not replacements. [Certain — code read]
2. **The rented GPU host the repo is built around is the wrong spend.** A Vultr L40S is about **$1.67/hour**
   (≈ $1,203/month full time; ≈ $200/month at 4 h/day) — far over the $60 capital ceiling — and it is **not needed for a
   masked knight**: today the Fold 8 did the voice at ~3× real time and hardware-encoded 720p30 at 8.6× real time. [Certain]
3. **Three of your candidates do not exist as projects** ("Kira", "LiveVTuber Stage" — nothing on GitHub or the web;
   "LiveVTuber" only matches 0-star stubs), two are hobby repos (ALIFETV 1★, ARTI 5★ — though ARTI is genuinely
   useful, see §4), and MoltStream is Kick-only with no commit since 2026-04-10. [Certain — GitHub search + web search]
4. **The safety guard would silence the show's main topic.** Qwen3Guard labels *"the Quran says Jesus was a prophet,
   not God — what do you say?"* as **Controversial (Politically Sensitive Topics)**, and LIVE-STREAM's default
   `block_controversial: true` blocks it. Hate and violence are correctly *Unsafe*. [Certain — ran it on the phone, §2]
5. **The 45-word cap can misquote scripture.** `trim_words` cuts mid-verse: John 1:14 came out as
   *"…and dwelt among us, and we beheld."* — a broken KJV quote, against the knight's core rule. [Certain — ran it]
6. **The brain cannot be a model on the phone.** Qwen3-1.7B on the Fold 8 answered "Is Jesus really God?" **in Dutch**
   with a one-line non-answer, at ~3 tokens/s; a full knight-memory prompt (~3,100 tokens) would take about a minute
   to read. Use a cloud model (§6). [Certain]
7. **Android throttles Termux.** This session Termux ran on 4 of 8 cores (affinity mask `0x33` = cpu 0,1,4,5) at
   ~1.3–1.5 GHz with ~2 GB RAM free next to StarNet. Kokoro dropped from 3× to 0.8× real time while a compile ran.
   A phone-hosted show needs Termux in front, the screen on, charger in — or a small CPU server (§5). [Certain — measured]
8. **YouTube's free quota caps chat reading at ~2.8 hours/day** with the current poller (5 units per call, 10,000/day,
   one call per 5 s = 3,600 units/hour). `liveChatMessages.streamList` (one long-lived call, also 5 units) is the fix the
   repo already lists as "not built". [Certain — arithmetic from Google's published quota table]

---

## 2. What is installed and verified on the Fold 8 today

All under `~/knight-live/` (outside every repo). Nothing in `/sdcard/Download/LIVE-STREAM-synced` was changed (pull-only).

| Part | What | Result | Evidence |
|---|---|---|---|
| Hardware video encode | Termux ffmpeg 9.1 `h264_mediacodec` | 20 s of 720p30 in **2.34 s (8.6× real time)**; libx264 veryfast 5×, ultrafast 12× | timed runs, 600 frames verified by ffprobe [Certain] |
| Inference runtime | `pkg install python-onnxruntime espeak` (5 new packages, 0 upgraded) | onnxruntime 1.32.0 loads on Android (NNAPI / XNNPACK / CPU providers) | import check [Certain] |
| **Knight voice** | Kokoro-82M int8 (Apache-2.0) via kokoro-onnx 0.4.7 (MIT) in `~/knight-live/.venv` | **3.0× real time idle** (13.8 s reply in 4.6 s), load 1 s; voices bm_george / bm_lewis / bm_fable / am_onyx | `out/knight-*.wav` [Certain] |
| Voice intelligibility | whisper.cpp base.en built on the phone, transcribed all 4 voices | every word right; WER 5.0 % = only "one" written as "1" | `out/knight-*.txt` [Certain] |
| Two Android blockers fixed | (a) phonemizer's `dlinfo` needs glibc `dlinfo()` → `/proc/self/maps` fallback; (b) kokoro-onnx sends int32 speed to a float input → dtype fix; plus an `espeakng_loader` stand-in pointing at Termux espeak-ng | both fixed in the venv only (`*.orig` kept) | runs above [Certain] |
| Voice server | `~/knight-live/knight_voice_server.py` — OpenAI-style `POST /v1/audio/speech` on 127.0.0.1:8880 | **LIVE-STREAM `09-VOICE/tts.py --backend kokoro --execute` works with zero code change** (4.18 s WAV, 24 kHz mono) | `out/tts-py-test.wav`, `out/voice-server.log` [Certain] |
| Safety guard | Qwen3Guard-Gen-0.6B Q8 (Apache-2.0) on llama.cpp `llama-server` :8092 | viewer checks: Bible questions Safe; Quran-vs-Jesus **Controversial → blocked**; hate + bomb Unsafe. Reply checks work **only with `--no-prefill-assistant`** (without it llama.cpp continues the reply instead of judging it, so every reply silently goes to review). 4–7 s per check on the phone | `out/guard.log` [Certain] |
| Stand-in brain | Qwen3-1.7B Q4_K_M on llama.cpp :8000 | plumbing only: 59 tok/s prompt, 3.2 tok/s output; answered in Dutch | `out/brain.log` [Certain] |
| **Full show rehearsal** | LIVE-STREAM `live_show.py` with mock Bible chat → guard → brain + knight memory → Kokoro → glow → MediaCodec segments → one file | **148 s 720p video, 3 spoken replies in the right order, guard block shown, picture + sound checked** (2 bugs found by listening, both fixed — §2a) | `out/rehearsal-phone.ts`, `out/rehearsal.log` [Certain] |

Disk: models 2.0 GB, builds 0.6 GB, venv 66 MB. Servers are started by hand (commands in §8); nothing autostarts.

### 2a. Rehearsal result

Run 2026-12-25 04:23–04:27 PST, all on the phone: `~/knight-live/run_rehearsal.sh` (mock Bible chat
`08-CHAT/knight_bible_test_chat.jsonl` → `live_show.py --tts kokoro --execute --speak-review`, stand-in brain with knight
memory ON at 2,500 chars, guard ON, MediaCodec). [Certain — every line below read from the files]

- **Output:** `~/knight-live/out/rehearsal-phone.ts` — 148.3 s, H.264 1280x720 30 fps + AAC 48 kHz stereo, 36.6 MB
  (MP4 copy in Download, see the end of this section).
- **Order was right:** Daniel's $5 Super Chat first, Grace's $2 Super Chat second, then Tom's chat question.
- **Guard did what §1.4 predicts:** Aisha's *"the Quran says Jesus was a prophet, not God"* → `skipped — guard:
  controversial (Politically Sensitive Topics)`. Spam and the "ignore previous instructions" troll never reached the
  model (no "?" or "knight" → not queued).
- **Scripture:** both quotes the brain used ("Before Abraham was, I am." John 8:58; "I am the way, the truth, and the
  life" John 14:6) are exact KJV fragments. Tom's Trinity answer reused John 8:58 — weak reasoning from the 1.7B stand-in.
- **Picture:** frames show the placeholder knight with voice-driven glow, a "Thank you! Daniel $5.00" card and captions
  (`~/knight-live/out/rehearsal-frames.jpg`).
- **Sound:** whisper.cpp on the phone transcribed the stream: every reply audible and in order — and it exposed two
  bugs, both **fixed after the run** and re-tested:
  1. each reply began with a stray `</think>` (Qwen3 with thinking switched off on llama.cpp) that the voice **spoke
     aloud** ("slash think…") and the captions showed → `clean_reply()` in live_brain.py strips it;
  2. "John 8:58" was read "John eight fifty-eight" → the voice server now says "John chapter 8, verse 58" (captions keep
     the short form); re-transcribed: *"…I am. John chapter 8 verse 58."*
  Download has `knight-rehearsal-phone-20261225-before-fixes.mp4` (+ `knight-rehearsal-frames-20261225.jpg`): the run
  from BEFORE these fixes, so it still shows and says both bugs.
- **Timing:** ~20–25 s of idle between replies = the stand-in brain (3 tok/s) plus the 4–7 s guard; with a cloud brain
  those gaps shrink to the model's latency plus ~2 s of voice [Likely].
- **Tests after the fixes (scratch clone):** test_live 31 passed / 0 failed (5 new checks: sentence-safe cap, open quote,
  `</think>`, exact KJV passes, non-KJV quote flagged), test_knight_memory 23/0, test_jobctl 28/0, routing_check pass,
  validate_config pass, check_knight_memory pass; check_links 57 broken of 302 — identical with and without these edits
  (pre-existing).
- **Saved:** local branch `phone-dataplane-20261225`, commit `d1d1218` in `~/knight-live/LIVE-STREAM-work` (remote set to
  GitHub, **not pushed** — it changes the documented "phone = control plane only" rule, so it is the owner's decision).

---

## 3. Code-level findings in LIVE-STREAM (fix before go-live)

| # | Finding | Where | Fix |
|---|---|---|---|
| 1 | `block_controversial: true` blocks the show's core questions (Islam / Jesus' deity) | `_shared/pipeline.example.json`, `07-LLM/moderation.py` | set `false` for this show (Unsafe stays blocked); keep the owner's blocklist |
| 2 | Reply-side guard broken on llama.cpp (assistant prefill) | `moderation.guard()` request shape | start llama-server with `--no-prefill-assistant`; vLLM's default (`continue_final_message=false`) is fine [Likely] |
| 3 | 45-word cap cuts verses mid-quote | `07-LLM/live_brain.py trim_words` | cut at the last full sentence; then verify every quoted verse against `kjv/whole-bible.txt` and drop a broken one (ARTI's `drop_partial_tail` idea) |
| 4 | Brain timeout hard-coded 30 s | `live_brain.ask_model` | made `brain.llm_timeout_seconds` configurable (done in the scratch clone) |
| 5 | Mock rehearsal quits after 2 idle segments — a slow brain never gets spoken | `05-PLAYOUT/live_show.py` | `--idle-patience N` (done in the scratch clone) |
| 6 | No phone encoder | `05-PLAYOUT/compose.py` | `LIVE_VIDEO_ENCODER=h264_mediacodec` → `-c:v h264_mediacodec -bitrate_mode cbr` (done in the scratch clone) |
| 7 | `avatar.json` passes Qwen3 voice "ryan" to every backend | `assets/avatars/*/avatar.json` + `09-VOICE/tts.py` | the phone voice server maps unknown names to `bm_george`; better: a per-backend voice field |
| 8 | Chat reader polls `list` (quota ≈ 2.8 h/day) | `08-CHAT/chat_reader.py` | add `streamList` |
| 9 | A lone `</think>` is spoken and captioned (Qwen3, thinking off, llama.cpp) | `live_brain.ask_model` | `clean_reply()` strips it (done in the scratch clone) |
| 10 | Bible references read as numbers ("John 858") | voice | spoken form in the phone voice server (done); captions unchanged |
| 11 | A misquoted verse could air | `live_brain.py` | `unverified_quotes()`: any 4+-word quote not word-for-word KJV → review, never auto-approved (done in the scratch clone) |

The scratch clone with fixes 4–6: `~/knight-live/LIVE-STREAM-work` (branch master + uncommitted edits; its local
`00-CONTROL/pipeline.json` is test-only: localhost brain/guard/voice, knight memory ON with 2,500 chars, 1280x720).

---

## 4. Ranked top 5 (outside projects) — what to take from each

Stars/pushed/issues read from the GitHub API on 2026-12-25. "Fit" = fit for THIS masked Bible-teaching knight.

| Rank | Project | License | Activity | Fit | Take this | Effort | Cost |
|---|---|---|---|---|---|---|---|
| 1 | **AITuber OnAir** — [shinshin86/aituber-onair](https://github.com/shinshin86/aituber-onair) (Japan) | MIT | 474★, 47 forks, 1 open issue, pushed 2026-12-25; live demo + hosted app | High as parts | `comment-intelligence` (prompt-injection / spam / baiting detection, answered-comment memory, summary of ignored comments), `kizuna` (viewer bond: stranger → acquaintance → regular → companion, decays with time), `manneri` (repetition detector). Gap found in code: its YouTube normaliser keeps no Super Chat amount — keep LIVE-STREAM's reader | 1–2 days to port ideas to Python, or run its Node packages beside StarNet | $0 |
| 2 | **Lumi_Nox** — [MIO-456/Lumi_Nox](https://github.com/MIO-456/Lumi_Nox) (China, real Bilibili two-host show) | MIT | 267★, pushed 2026-12-24 | High | `memory/` (SQLite viewer facts, lazy time decay, post-stream batch extraction, `guard_facts`), `core/speech_output_arbiter.py` (one voice at a time: queue / drop / interrupt), show rundown director | ~1 day (Python, same shape as LIVE-STREAM) | $0 + cents of batch LLM |
| 3 | **ARTI** — [bohanyt/arti](https://github.com/bohanyt/arti) (Indonesia) | MIT | 5★, pushed 2026-12-15 — but runs on real YouTube streams with counted results (52 min: 92 chat turns, 132 spoken replies) | High (closest twin: YouTube + Claude + memory + donations) | `brain/reply_policy.py` (sentence-safe caps), `chat/thanks_once.py` + `yt_paid.py` (thank each Super Chat once), `memory/stream_notes.py` (session notes, recall). Uses Supertonic TTS | hours (patterns) | $0 |
| 4 | **Open-LLM-VTuber** — [Open-LLM-VTuber/Open-LLM-VTuber](https://github.com/Open-LLM-VTuber/Open-LLM-VTuber) | MIT | 15.4k★, 1.9k forks, last push 2026-05-15 (quiet 7 months) | Medium | adapter reference (sherpa-onnx ASR/TTS, many LLMs, voice interruption). Live2D face, no YouTube Super Chats (the repo's own 12-16 finding) | reference only | $0 |
| 5 | **LiveTalking** — [lipku/LiveTalking](https://github.com/lipku/LiveTalking) (China) | Apache-2.0 | 12.2k★, pushed 2026-12-17 | Low now | real-time lip-synced face (MuseTalk / Wav2Lip / ER-NeRF) over WebRTC/RTMP — the path if an unmasked second host is ever wanted | 2–3 days | NVIDIA GPU (~$1.67/h) |

Checked and not chosen:
- **AIRI** ([moeru-ai/airi](https://github.com/moeru-ai/airi), MIT, 52.6k★, pushed today) — the most popular AI-VTuber project, but a desktop/web
  companion (Electron/Vue, 7,168 files) with a Bilibili plugin and no YouTube Super Chat path in the tree. Only if a
  real-time 3D VRM knight is wanted later.
- **CyberVerse** ([dsd2077/CyberVerse](https://github.com/dsd2077/CyberVerse), GPL-3.0, 2.2k★, active) — self-hosted digital-human agent (WebRTC, RAG,
  memory); the face needs a GPU; GPL — keep out of LIVE-STREAM code.
- **Cortico** ([Pal-AI-Lab/Cortico](https://github.com/Pal-AI-Lab/Cortico), MIT core, 396★) — event-stream agent harness; its VTuber world is
  AGPL-3.0 + CLA. Redundant with StarNet.
- **MoltStream** ([skaggsxyz/moltstream](https://github.com/skaggsxyz/moltstream), MIT, 65★, last push 2026-04-10) — Kick + OBS + paid TTS. Worth
  copying one idea: MCP control tools (status / start / stop / traces) for StarNet.
- **Kokoro Engine** ([chyinan/Kokoro-Engine](https://github.com/chyinan/Kokoro-Engine), MIT, 207★) — desktop companion engine, not a stream runtime.
- **aituber-kit** (tegnike, 1.15k★) — custom licence: commercial use needs a paid licence → excluded for a monetised channel.
- **Duix-Mobile** (8.4k★) — the only real-time talking face that runs on Android itself, but a custom licence
  ("Powered by Duix.com") and a photoreal face → not this knight.
- **Korea:** no open-source AI-VTuber stack surfaced in this search; Chinese search surfaced only GPU lip-sync digital
  humans (LiveTalking, OpenTalking, DeepLive). [Likely — two searches, not exhaustive]
- ALIFETV (1★), LiveVTuber stubs (0★): hobby repos. "Kira", "LiveVTuber Stage": not found.

---

## 5. Recommended Knight architecture

```
YouTube chat ─(Data API: streamList; key in env)─► 08-CHAT chat_reader ─► inbox.jsonl (Super Chat amount, tier)
      ▼
07-LLM live_brain: paid first ─► rules + comment triage (AITuber OnAir ideas) ─► guard IN (Unsafe only)
      │   context = persona + knight_memory (core rule, theme, matched notes, EXACT KJV) + viewer memory (Lumi_Nox SQLite, bond level)
      ▼
reasoning: cloud model — direct API for each reply (fast) | StarNet /v1 for prep + review (visible, booked in the ledger)
      ▼
sentence-safe trim ─► KJV quote verifier (every quote must match kjv/whole-bible.txt) ─► guard OUT ─► review | approved
      ▼
09-VOICE: Kokoro-82M on CPU (bm_george) ─► WAV
      ▼
10-AVATAR: masked knight clip bank (Blender clay → Higgsfield, rendered BEFORE air) + voice-driven visor glow + captions + supporter cards
      ▼
05-PLAYOUT: compose (h264_mediacodec phone | libx264 CPU server | NVENC GPU) ─► feeder (one continuous stream, idle fills gaps)
      ─► RTMP — only when live_enabled + approvals/go-live.json + --confirm-live + STREAM_KEY are ALL present (owner only)
```

Where it runs:
- **Phase A — now, $0:** the phone is a complete rehearsal box (everything above except the cloud brain is installed).
- **Phase B — regular shows (recommended):** a small CPU server (2–4 vCPU) as the data plane, same code; the phone
  stays the control plane. Keeps the repo's two-plane rule — only "GPU host" becomes "CPU host". No Android throttling,
  steady upload, phone free for StarNet. Price not checked today (typically $5–10/month [Guessing]); Kokoro on a server
  CPU at real-time-or-better is [Likely] (the phone already does 3×).
- **Phase C — optional:** an hourly GPU only for heavy pre-air jobs (Cycles renders, Wan idle loops), destroyed after.

The cinematic pipeline feeds the show through `10-AVATAR`: each new gesture (raise sword, open scroll, kneel, point)
is blocked in grey clay (`blender-to-ai-video` skill), enhanced on Higgsfield once (credits only with
`approvals/enhance-<job>.json`), QC'd, and added to the avatar package; the brain tags each reply with one gesture.

---

## 6. Brain: model choice and cost

Per reply ≈ 3,500 input tokens (knight memory block measured at 12.3–12.6k chars ≈ 3.1k tokens + persona) and ~80
output tokens. Prices: Anthropic first-party list, from the claude-api skill's model table (cached 2026-11-03) [Likely current].

| Model | $/M in / out | Per reply (no cache) | ~80 replies/hour | 4 h/day × 30 |
|---|---|---|---|---|
| Claude Haiku 5.5 | 0.10 / 0.50 | $0.0004 | $0.03 | ~$4 |
| Claude Sonnet 5.5 | 2 / 10 | $0.0078 | $0.62 | ~$75 |
| Claude Opus 5.5 | 4 / 20 | $0.0156 | $1.25 | ~$150 |
| Claude Fable 5.2 | 8 / 40 | $0.031 | $2.50 | ~$300 |

Thinking tokens add output cost on all of these (thinking is on by default; set low effort for chat). Prompt caching
can cut the stable part (core rule + persona + theme). Only Haiku fits the $60 ceiling for daily shows; quality must be
judged on real questions first — **the owner's call**. StarNet `/v1` wraps each call in a full agent run (station
prompt, tools, reflection): a 2026-10-27 one-word Sonnet run cost $0.098 that way, so per-reply use through `/v1` must
be measured before it is chosen.

---

## 7. How StarNet runs it unattended

- **The seam already exists:** StarNet v0.15.4 serves an OpenAI-compatible `POST /v1/chat/completions`
  (`sidecar/openai-compat.js`): `model` = a roster agent id, each call is a StarNet task run — on the station floor,
  booked in the ledger, transcript in the channel store. **It is OFF**: it needs `STARNET_API_KEY` (≥16 chars) in
  `~/.config/starnet/env` and a restart (owner's yes). LIVE-STREAM's brain already speaks this protocol; it only needs
  an `Authorization: Bearer` header.
- **Routines (each needs the owner's enable + grant):**
  1. *Knight show prep* (NIGHT4CHRIST, before a show): reads knight-memory TODOs + the last show summary → writes the
     show rundown spec (topic, 3 teaching segments, KJV refs passed through `_tools/check_knight_memory.py`) → Outbox.
  2. *Knight post-show review* (after a show): reads `07-LLM/outbox/replies.jsonl` + the chat inbox → viewer facts
     (Lumi_Nox-style batch), replies that failed checks, new questions → proposed knight-memory notes as a branch in a
     separate LIVE-STREAM clone → Outbox.
  3. *Knight health* (during show windows): voice :8880, brain, chat heartbeat, feeder → notify the owner on failure.
  4. *Clip requests*: DIRECTOR/PRODUCER queue clay → Higgsfield jobs; credits only with an approval file.
- **Sync:** GitHub master stays the truth → the phone's synced copy pulls every 5 min; StarNet writes only through a
  separate clone + branch, never into `/sdcard/Download/LIVE-STREAM-synced`.
- **Owner taps that remain (on purpose):** once — YouTube Data API key + `STARNET_API_KEY` into the env, one restart;
  per show — the go-live tap (gates stay owner-only); weekly — approve knight-memory changes.

---

## 8. First 3 integration steps (exact files + commands)

**Step 1 — land the phone data plane in LIVE-STREAM (DONE locally as commit `d1d1218`; push = owner's yes):**
```bash
cd ~/knight-live/LIVE-STREAM-work && git log --oneline -1      # d1d1218 PROPOSAL (owner decision): phone data plane
# in it: 09-VOICE/kokoro_phone_server.py, 05-PLAYOUT/compose.py (LIVE_VIDEO_ENCODER), 05-PLAYOUT/live_show.py (--idle-patience),
#        07-LLM/live_brain.py (clean_reply, sentence-safe cap, KJV quote verifier, llm_timeout_seconds), 5 new tests, mock Bible chat
# still the owner's decisions (not edited): _shared/pipeline.example.json brain.block_controversial -> false;
#        _shared/routing-rules.md + 09-VOICE/AGENTS.md (may the phone run voice/compose for rehearsals or shows?)
python3 00-CONTROL/tests/test_live.py && python3 00-CONTROL/tests/test_knight_memory.py && python3 _tools/routing_check.py
git push origin phone-dataplane-20261225        # a branch, not master — only after the owner says yes
```

**Step 2 — give the brain a real model through StarNet (owner: one env line + one restart):**
```bash
# owner, in Termux (the key is never shown):
k=$(head -c 48 /dev/urandom | base64 | tr -dc 'A-Za-z0-9' | head -c 40); printf 'STARNET_API_KEY=%s\n' "$k" >> ~/.config/starnet/env; unset k
# restart StarNet with the clean recipe in CLAUDE.md (receipts 0 first), then check:
set -a; . ~/.config/starnet/env; set +a; curl -s -H "Authorization: Bearer $STARNET_API_KEY" http://127.0.0.1:8787/v1/models
# then in LIVE-STREAM: llm.base_url http://127.0.0.1:8787/v1, llm.model <agent id>, and live_brain.py sends the bearer header.
```

**Step 3 — first rehearsal on REAL chat, still to a file:**
```bash
# owner: a YouTube Data API v3 key saved as YOUTUBE_API_KEY in the env; an unlisted test broadcast in YouTube Studio
~/knight-live/.venv/bin/python ~/knight-live/knight_voice_server.py &          # voice on :8880
cd ~/knight-live/LIVE-STREAM-work && LIVE_VIDEO_ENCODER=h264_mediacodec \
  python3 05-PLAYOUT/live_show.py --video-id <VIDEO_ID> --execute --speak-review --out ~/knight-live/out/rehearsal-real-chat.ts --size 1280x720
```

Start/stop the phone servers (by exact PID only — never `pkill -f`, which can match its own shell):
```bash
~/knight-live/.venv/bin/python ~/knight-live/knight_voice_server.py --port 8880 &       # voice
~/knight-live/vendor/llama.cpp/build/bin/llama-server -m ~/knight-live/models/llm/Qwen3Guard-Gen-0.6B.Q8_0.gguf \
  --host 127.0.0.1 --port 8092 -c 2048 -t 4 --jinja --no-prefill-assistant -a guard &   # guard
pgrep -af '[k]night_voice_server|[l]lama-server'      # then: kill <pid>
```

---

## 9. Not verified / open

- The cloud brain end to end (needs the owner's yes to spend, or `STARNET_API_KEY` + restart).
- RTMP to YouTube, the YouTube API itself, `streamList` (not built).
- A CPU server data plane (needs a purchase); Kokoro speed there [Likely] fine.
- Long-run phone thermals/battery over a 1–2 h show; Termux cpuset when the screen is off.
- Guard speed: 4–7 s per check on the throttled phone CPU; on a server or GPU it should be well under a second [Likely].
- Quality of any model on real apologetics questions (needs an eval set from `knight-memory/objections-qa.md`).

## Sources

GitHub API + repos named above (read 2026-12-25); Google: [liveChatMessages.streamList](https://developers.google.com/youtube/v3/live/docs/liveChatMessages/streamList),
[quota costs](https://developers.google.com/youtube/v3/determine_quota_cost); [Vultr L40S](https://www.vultr.com/products/cloud-gpu/nvidia-l40s/) (~$1.67/h, via search);
[awesome-ai-vtubers](https://github.com/proj-airi/awesome-ai-vtubers); [kokoro-onnx releases](https://github.com/thewh1teagle/kokoro-onnx/releases);
[whisper.cpp](https://github.com/ggml-org/whisper.cpp); [llama.cpp](https://github.com/ggml-org/llama.cpp);
[Qwen3Guard-Gen-0.6B GGUF](https://huggingface.co/mradermacher/Qwen3Guard-Gen-0.6B-GGUF).
