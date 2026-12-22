<div align="center">
  <img src="assets/mavdown_logo.svg" alt="Maven Downloader Logo" width="112" height="112" />
  <h1>Maven Downloader (Mavdown)</h1>
  <p><strong>Desktop media studio for fast, watermark-free video, photo album, Ugoira, and audio downloads powered by a Multi-Tier Engine architecture.</strong></p>

  <p>
    <img src="https://img.shields.io/badge/platform-Windows%2010%20%7C%2011%20x64-1B3256?style=flat-square" alt="Windows 10/11 x64" />
    <img src="https://img.shields.io/badge/frontend-.NET%2010%20WPF-3560A8?style=flat-square" alt=".NET 10 WPF" />
    <img src="https://img.shields.io/badge/core-Python%203.10%2B-2A4D8A?style=flat-square" alt="Python 3.10+" />
    <img src="https://img.shields.io/badge/license-MIT-5588DD?style=flat-square" alt="MIT License" />
  </p>

  <p>
    <a href="#key-features">Features</a> &middot;
    <a href="#supported-platforms">Platforms</a> &middot;
    <a href="#getting-started">Getting Started</a> &middot;
    <a href="#architecture">Architecture</a> &middot;
    <a href="#testing--ci">Testing</a> &middot;
    <a href="#license">License</a>
  </p>
</div>

<br />

<p align="center">
  <img src="https://res.cloudinary.com/ds4a54vuy/image/upload/v1790796075/Screenshot_mavdown_1_2.png" alt="Maven Downloader Studio Screenshot" width="900" />
</p>

---

## Overview

**Maven Downloader (Mavdown)** combines a modern **C# .NET 10 WPF desktop studio** (`Mavdown.Desktop`) with a **Python Multi-Tier Engine** (`mav_core.py`) communicating over bidirectional UTF-8 JSON-RPC IPC. A legacy **Python CustomTkinter** interface (`mavdown.py`) is also included for cross-platform development.

- **Tier 1 (Fast REST & Scraper Engines):** Sub-second metadata inspection, watermark-free video streams, and full-resolution photo albums for supported platforms.
- **Tier 2 (Enterprise Fallback):** `yt-dlp` paired with `aria2c` (up to 16 concurrent connections), `FFmpeg` / `FFprobe`, and an embedded `Node.js` runtime for YouTube JS challenges.
- **End-User Standalone Releases:** Release installers bundle a compiled `mav_core.exe` alongside a self-contained `.NET 10` WPF runtime, requiring no separate Python or .NET installation.

---

## Key Features

### Modern Desktop Studio (`Mavdown.Desktop`)
- **Perceptual OKLCH Dynamic Palette:** `GatePaletteService` extracts dominant tones from media cover art and derives every surface, border, hover state, and text tone purely in OKLCH space with constant hue and enforced contrast.
- **Theme Modes:** Switch between *Dark Adaptive*, *Auto Dynamic*, and *Static Dark* modes.
- **Adaptive Studio Controls:** Automatically switches between Video/Audio parameters, Photo/Slide HD mode, and Pixiv Ugoira (`MP4` / `GIF`) mode based on inspected media.
- **Full Preference Persistence:** Automatically saves and restores extraction mode, container, video/audio codecs, resolution, audio format and bitrate, subtitle presets and ISO codes, option toggles, theme mode, and `yt-dlp` update channel.
- **Engine Health Monitoring:** Live IPC status badge (`MULTI-TIER ENGINE` / `ENGINE OFFLINE`) with clear error reporting if the backend stops unexpectedly.

### Download & Media Processing
- **Multi-Thread Acceleration:** Optional `aria2c` 16-connection acceleration for large streams.
- **UTF-8 Safe Output:** Passes `--encoding utf-8` to `yt-dlp` so Japanese, Chinese, Korean, and other non-ASCII titles render accurately in the console on Windows.
- **Thumbnail & Metadata Embedding:** Embeds JPEG cover art and metadata via `FFmpeg` / `yt-dlp` for MP4, MKV, MOV, MP3, M4A, and FLAC outputs.
- **Multi-Candidate Thumbnail Resolver:** Scores platform cover variants, verifies image integrity with Pillow, falls back to `FFmpeg` stream frame capture, and walks down YouTube's thumbnail resolution chain.
- **Subtitle & Lyrics Automation:** Downloads and embeds soft subtitles (default active P0 track) for videos, or generates synchronized `.lrc` lyrics files in audio-only mode.
- **Batch Queue & Clipboard Monitor:** Queue multiple URLs manually or import from `.txt` files, with optional automatic clipboard URL detection and share-text sanitization.

### Download History Library
- **Startup Preloading & Background Healing:** Loads history quickly with cached thumbnails, server cover priority, and automatic metadata enrichment.
- **Rich Technical Metadata:** Displays platform badges, format tags, creator attribution, resolution, duration, and file size.
- **Quick Actions & Search:** Instant search by title, creator, platform, or format, with one-click media playback and Explorer reveal.

### Storage & Reliability
- **Isolated User Data (`%LOCALAPPDATA%`):** Stores `config.json`, `history.json`, thumbnail caches, updated `yt-dlp` binaries, and `crash.log` in `%LOCALAPPDATA%\SayMaven\Mavdown\`, avoiding UAC permission issues when installed in `C:\Program Files`.
- **Platform Organization:** Optionally sorts downloads into dedicated subfolders (`Mavdown_YouTube`, `Mavdown_TikTok`, `Mavdown_Pixiv`, etc.).
- **Session Persistence:** Supports browser cookie selection plus dedicated session sign-in for Pixiv and Bilibili.

---

## Supported Platforms

| Platform | Engine Tier | Highlights |
| --- | --- | --- |
| **YouTube** | Tier 2 (`yt-dlp` + `Node.js`) | Up to 4K UHD 60FPS HDR, H.264 / VP9 / AV1 selection, MP3/M4A/FLAC/WAV/OPUS audio, soft subtitles, cover embedding |
| **TikTok** | Tier 1 + Tier 2 | Watermark-free HD video, `[TikTok Slide]` photo albums, original audio, multi-candidate covers |
| **Douyin** | Tier 1 + Tier 2 | Dual-engine UHD extraction, share-text URL sanitizer, photo slides, BGM extraction |
| **Instagram** | Tier 1 + Tier 2 | Reels, video posts, and multi-photo carousel albums |
| **Twitter / X** | Tier 1 + Tier 2 | Multi-endpoint FxTwitter API with retry, single-photo and multi-media HD downloads, multi-bitrate video |
| **Pinterest** | Tier 1 + Tier 2 | MP4 video, GIF, and automatic `/originals/` master image resolution |
| **Pixiv** | Tier 1 | Illustrations, multi-page manga, Ugoira (`MP4` / `GIF`), browser CDP session login |
| **Bilibili** | Tier 1 + Tier 2 | Multi-resolution extraction, session support, guest Akamai rate-limit mitigation (Error 492) |
| **Facebook** | Tier 1 + Tier 2 | Public videos, Reels, and HD photo posts |
| **Direct Media URLs** | Tier 1 (`generic.py`) | Instant inspection and download for direct image, video, and audio links |
| **Other Sites** | Tier 2 (`yt-dlp`) | SoundCloud, Vimeo, Twitch, Reddit, Dailymotion, NicoNico, and thousands more |

---

## Architecture

```text
Mavdown.Desktop (C# .NET 10 WPF) / ui/ (Python CustomTkinter)
                         |
           UTF-8 JSON-RPC IPC (mav_core.py / mav_core.exe)
                         |
            +------------+------------+
            |                         |
   Tier 1: Fast Engines      Tier 2: Fallback Engine
   (engines/router.py)       (downloader.py)
            |                         |
   tiktok, douyin,           yt-dlp + aria2c (16x)
   instagram, twitter,       + FFmpeg / FFprobe
   pinterest, facebook,      + Node.js JS runtime
   bilibili, pixiv, generic
```

### Repository Structure

```text
mavdown/
├── .github/workflows/ci.yml   # GitHub Actions CI workflow
├── assets/                    # Active logo (SVG/PNG/ICO), alternate logo, installer art, archived icons
│   ├── mavdown_logo.svg       # Primary Wave Crest vector logo
│   ├── mavdown_logo_anchor.svg# Alternate Sea Anchor vector logo
│   ├── mavdown_logo.png       # 256x256 RGBA desktop app icon
│   ├── mavdown_logo.ico       # Multi-size Windows icon
│   └── old/                   # Archived previous icons
├── bin/                       # Local binaries (yt-dlp, aria2c, ffmpeg, ffprobe, node)
├── docs/
│   └── PIXIV_IMPLEMENT.md     # Pixiv integration notes
├── engines/                   # Tier 1 platform engines & router
│   ├── base.py                # Streaming downloads, ffprobe probing, remuxing, cover embedding
│   ├── router.py              # Platform detection & engine dispatcher
│   ├── bilibili.py
│   ├── douyin.py
│   ├── facebook.py
│   ├── generic.py
│   ├── instagram.py
│   ├── pinterest.py
│   ├── pixiv.py
│   ├── tiktok.py
│   └── twitter.py
├── Mavdown.Desktop/           # C# .NET 10 WPF Desktop Edition
│   ├── App.xaml               # OKLCH palette tokens & control templates
│   ├── App.xaml.cs            # Startup & %LOCALAPPDATA% crash logging
│   ├── MainWindow.xaml        # Studio layout
│   ├── MainWindow.xaml.cs     # UI logic, persistence, IPC event wiring
│   ├── Models/                # HistoryItem, QueueItem
│   └── Services/              # PythonBridge & GatePaletteService
├── tests/
│   └── test_core.py           # Core unit tests
├── ui/                        # Python CustomTkinter Edition
├── config.py                  # Config, binary resolution & %LOCALAPPDATA% isolation
├── downloader.py              # Download orchestrator & yt-dlp command builder
├── gui.py                     # Backward-compatibility GUI gateway
├── history.py                 # Thread-safe history manager & thumbnail cache
├── mav_core.py                # Headless JSON-RPC daemon
├── mavdown.py                 # CustomTkinter entry point
├── requirements.txt           # Python dependencies
├── AGENTS.md                  # Architecture & engineering guidelines
└── LICENSE                    # MIT License
```

---

## Getting Started

### Prerequisites (Source Development)
- **OS:** Windows 10 or Windows 11 (64-bit)
- **Python:** 3.10 or higher
- **.NET SDK:** .NET 10.0 SDK (for `Mavdown.Desktop`)

### Installation

```bash
git clone https://github.com/SayMaven/mavdown.git
cd mavdown
pip install -r requirements.txt
```

Place the required runtime binaries in `bin/`:
- `yt-dlp.exe`
- `ffmpeg.exe` and `ffprobe.exe`
- `aria2c.exe`
- `node.exe`

### Running from Source

**C# .NET 10 WPF Edition (Recommended):**
```bash
dotnet run --project Mavdown.Desktop
```

Build Release output:
```bash
dotnet build Mavdown.Desktop/Mavdown.Desktop.csproj -c Release
```

**Python CustomTkinter Edition:**
```bash
python mavdown.py
```

---

## Testing & CI

```bash
# Run unit tests
python -m unittest discover -s tests

# Verify Python syntax across modules
python -c "import compileall; compileall.compile_dir('.', quiet=1)"
```

GitHub Actions (`.github/workflows/ci.yml`) automatically runs syntax verification and unit tests on Windows Server for every push and pull request.

---

## Contributing & Guidelines

See [AGENTS.md](AGENTS.md) for architecture details, thread-safety conventions (`ui_queue`), and UI typography rules.

## License

Released under the [MIT License](LICENSE).
