# 🎙️ VoiceFlow AI

> **Japanese anime-style voice generation from the CLI — powered by VOICEVOX.**  
> テキストをアニメ音声に変換する、CLIファースト・API対応のAI音声生成ツール。

[![License: MIT](https://img.shields.io/badge/License-MIT-purple.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue)](https://www.python.org/)
[![VOICEVOX](https://img.shields.io/badge/Engine-VOICEVOX-orange)](https://voicevox.hiroshiba.jp/)
[![Docker Ready](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker)](https://hub.docker.com/r/voicevox/voicevox_engine)

---

## ✨ Features

- 🗣️ **テキスト → 音声 (Japanese TTS)** — Convert Japanese scripts to high-quality voice audio in seconds
- 🎌 **アニメキャラ音声** — Anime-style voices including ずんだもん, ゆっくりボイス, 琴葉 茜/葵, and more
- 🐢 **スロー音声モード（ゆっくり・落ち着いたナレーション）** — Built-in slow/calm narration mode, perfect for Yukkuri 実況 and explainer videos
- ⚡ **高速生成** — Audio generated in ~3 seconds, even for long scripts
- 🖥️ **CLI ファースト** — Generate voice directly from your terminal with a single command
- 🔌 **API Ready** — REST API wrapper for integration into automation pipelines and backend services
- ☁️ **クラウド対応** — No local GPU required; Docker-based VOICEVOX engine runs anywhere
- 🎬 **YouTube / TikTok 向け** — Optimized output format (WAV/MP3) ready to drag-and-drop into video editors

---

## 🎬 Demo

```bash
# Generate anime-style voice in one command
voiceflow generate --text "ずんだもんなのだ！よろしくお願いします。" --voice zundamon --out hello.wav

# Slow narration mode (ゆっくり実況スタイル)
voiceflow generate --text "今日は面白いゲームを紹介するよ。" --voice yukari --slow --out intro.wav

# Pipe from a script file
cat script.txt | voiceflow generate --voice zundamon --slow --out narration.wav
```

**Output:** `narration.wav` — ready to import into DaVinci Resolve, Premiere, CapCut, etc.

---

## 📦 Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-org/voiceflow-ai.git
cd voiceflow-ai
```

### 2. Start VOICEVOX Engine (Docker)

```bash
docker pull voicevox/voicevox_engine:cpu-ubuntu20.04-latest

docker run -d \
  --name voicevox \
  -p 50021:50021 \
  voicevox/voicevox_engine:cpu-ubuntu20.04-latest
```

> GPU users: replace `cpu-ubuntu20.04-latest` with `nvidia-ubuntu20.04-latest` and add `--gpus all`

Verify the engine is running:

```bash
curl http://localhost:50021/version
# → "0.19.0" (or similar)
```

### 3. Python setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

pip install -r requirements.txt
pip install -e .               # Install voiceflow CLI
```

### 4. Verify installation

```bash
voiceflow --version
# → VoiceFlow AI v0.1.0
```

---

## 🚀 Usage

### Step 1 — List available voices

```bash
voiceflow voices list
```

```
ID   Name              Style           Engine
---  ----------------  --------------  ----------
1    ずんだもん          ノーマル         VOICEVOX
2    ずんだもん          あまあま          VOICEVOX
3    ゆっくりボイス       定番実況          STANDARD
4    四国めたん          ノーマル         VOICEVOX
5    琴葉 茜            標準             A.I.VOICE
6    琴葉 葵            標準             A.I.VOICE
7    カキョウ ヨサリ      クール           A.I.VOICE
8    タンゲ コトエ        癒やし           A.I.VOICE
```

### Step 2 — Generate audio

```bash
# Basic generation
voiceflow generate \
  --text "こんにちは！今日もよろしくお願いします。" \
  --voice zundamon \
  --out output.wav

# Slow / calm narration mode (ゆっくりナレーション)
voiceflow generate \
  --text "今日紹介するのは、とても便利なツールです。" \
  --voice yukari \
  --slow \
  --speed 0.8 \
  --pitch 0 \
  --out narration.wav

# From a .txt script file
voiceflow generate \
  --file script.txt \
  --voice zundamon \
  --slow \
  --out full_narration.wav
```

### Step 3 — Use in your video

Export your `.wav` or `.mp3` and drag into any video editor:
- DaVinci Resolve
- Adobe Premiere
- CapCut (TikTok)
- AviUtl

---

## 🛠️ Example Commands

```bash
# --- Voice selection ---
voiceflow generate --text "テスト音声です" --voice 1          # By ID
voiceflow generate --text "テスト音声です" --voice zundamon   # By name alias

# --- Speed & pitch control ---
voiceflow generate --text "ゆっくり話します" --voice yukari \
  --speed 0.75 --pitch -2 --out slow.wav

# --- Slow mode shorthand (preset: speed=0.8, intonation=calm) ---
voiceflow generate --text "落ち着いた解説です" --voice kakyo --slow

# --- MP3 output ---
voiceflow generate --text "TikTok用の音声" --voice kotone --format mp3 --out tiktok.mp3

# --- Batch from JSONL script ---
voiceflow batch --input scenes.jsonl --out ./audio/

# --- API server mode ---
voiceflow serve --port 8080
```

---

## 📤 Output Example

```
$ voiceflow generate --text "ずんだもんなのだ！" --voice zundamon --slow --out demo.wav

  VoiceFlow AI v0.1.0
  ────────────────────────────────
  Voice     : ずんだもん (ID: 1)
  Mode      : スロー (speed: 0.80, pitch: 0)
  Input     : 9 chars
  Engine    : VOICEVOX @ localhost:50021
  ────────────────────────────────
  ✔ Audio query created    (0.12s)
  ✔ Synthesis complete     (1.84s)
  ✔ Saved → demo.wav       (2.1 MB, 4.3s duration)
```

---

## 🎌 Supported Voices

| Name | Style | Engine | Alias |
|------|-------|--------|-------|
| ずんだもん | 元気・明るい | VOICEVOX | `zundamon` |
| ゆっくりボイス | 定番実況スタイル | STANDARD | `yukari` |
| 四国めたん | ノーマル | VOICEVOX | `metan` |
| 春日部つむぎ | ノーマル | VOICEVOX | `tsumugi` |
| 琴葉 茜 | 標準 | A.I.VOICE | `akane` |
| 琴葉 葵 | 標準 | A.I.VOICE | `aoi` |
| カキョウ ヨサリ | クール女性 | A.I.VOICE | `kakyo` |
| タンゲ コトエ | 癒やし・清楚 | A.I.VOICE | `kotone` |

> More voices coming soon. See `voiceflow voices list` for the full live list.

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────┐
│                  VoiceFlow AI                       │
│                                                     │
│  ┌──────────┐    ┌────────────┐    ┌─────────────┐  │
│  │  CLI     │    │  REST API  │    │  Web (beta) │  │
│  │ (Click)  │    │  (FastAPI) │    │  (Astro)    │  │
│  └────┬─────┘    └─────┬──────┘    └──────┬──────┘  │
│       │                │                  │         │
│       └────────────────┼──────────────────┘         │
│                        ▼                            │
│              ┌──────────────────┐                   │
│              │  VoiceFlow Core  │                   │
│              │  - Text parser   │                   │
│              │  - Slow mode     │                   │
│              │  - Voice router  │                   │
│              └────────┬─────────┘                   │
│                       │ HTTP                        │
│                       ▼                             │
│              ┌──────────────────┐                   │
│              │  VOICEVOX Engine │  (Docker)         │
│              │  localhost:50021  │                   │
│              └──────────────────┘                   │
│                       │                             │
│                       ▼                             │
│              ┌──────────────────┐                   │
│              │   WAV / MP3 out  │                   │
│              └──────────────────┘                   │
└─────────────────────────────────────────────────────┘
```

---

## 🗺️ Roadmap

- [x] CLI: basic text → WAV generation
- [x] Slow/calm narration mode (`--slow` flag)
- [x] Voice aliases and ID-based selection
- [x] Docker-based VOICEVOX engine integration
- [ ] MP3 export support
- [ ] Batch mode from `.jsonl` scene files
- [ ] REST API server (`voiceflow serve`)
- [ ] Web UI (browser-based editor)
- [ ] Multi-speaker scripts (A/B conversation format)
- [ ] Subtitle / SRT sync export
- [ ] Cloud deployment (Fly.io / Railway one-click)
- [ ] Premium voice packs (A.I.VOICE integration)

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

> VOICEVOX and character voice models are subject to their respective [VOICEVOX Terms of Use](https://voicevox.hiroshiba.jp/term/).  
> Please review character-specific usage terms before publishing commercially.

---

<p align="center">
  Made with ❤️ for YouTube creators, TikTok creators, and Yukkuri 実況 fans.
</p>
