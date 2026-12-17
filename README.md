# Flow Video Remake (`flow-video-remake`)

An **Antigravity Skill** for frame-synced **1:1 video replication** and **1:1 Subject-Swap remakes** (e.g., swapping a shrimp protagonist into a Tancho koi carp while keeping 100% of camera choreography, cuts, timing, lighting, and art-style transitions) in **Google Flow** (`https://flow.google.com`) using **`Omni 1.2 Flash`**.

> 用 **Google Antigravity** 内置浏览器 + **Google Flow（`Omni 1.2 Flash`）** 实现参考视频的 **帧级 1:1 复刻** 与 **1:1 一键换主角二创**，内置精确切点检测、去水印切片、自动场景拼装及上下同步对比播放器生成脚本。

---

## Features / 核心特性

- **Exact Cut Segmentation & Watermark Cleanup** (`scripts/segment_reference.py`): Detects scene cuts via OpenCV HSV histograms (or accepts manual timestamps), cleanly inpaints corner watermarks, exports `ref_S01.mp4..ref_S0N.mp4` + Start/End PNG keyframes, and outputs `segments_manifest.json` mapped directly to Flow's integer duration slider (`3s–15s`).
- **Two Proven Generation Modes (`Omni 1.2 Flash`, `Video -> Ingredients`)**:
  - **1:1 Exact Remake**: Attach `ref_S0X.mp4` + `ref_S0X_start.png` + `ref_S0X_end.png` for frame-exact timing and transitions.
  - **1:1 Subject-Swap Remake**: Generate a `0-credit` anchor image (`Nano Banana 2.1`) of your new protagonist, then attach **ONLY `ref_S0X.mp4` + `NEW_SUBJECT_IMG`** (excluding old Start/End PNGs so the old subject never leaks back in).
- **Automated Comparison Deliverables** (`scripts/build_comparison.py`): Generates a frame-synced top-and-bottom stacked `.mp4`, a per-second side-by-side contact sheet `.jpg`, and a zero-dependency interactive HTML synced dual-video player (with audio track toggle, slow-motion, and `←`/`→` frame stepping).
- **Battle-Tested Prompt & Pitfall Reference** (`references/prompt-patterns.md`): Includes micro-beat prompt templates and real-world fixes (such as avoiding literal material translations like `"donkey-hide"` in shadow puppetry).

---

## Prerequisites / 前置依赖

1. Install the [WeZZard/antigravity-flow](https://github.com/WeZZard/antigravity-flow) plugin and sign in to `https://flow.google.com/` inside Antigravity's built-in browser.
2. Python 3.10+ with OpenCV, NumPy, and Pillow:
   ```bash
   pip install opencv-python numpy pillow
   ```

---

## Installation / 安装方式

### Global Antigravity Skill (Recommended)
```bash
git clone https://github.com/2603108757-cell/flow-video-remake.git ~/.gemini/config/skills/flow-video-remake
```

### Windows PowerShell
```powershell
git clone https://github.com/2603108757-cell/flow-video-remake.git "$env:USERPROFILE\.gemini\config\skills\flow-video-remake"
```

### Workspace-Scoped Skill
```bash
git clone https://github.com/2603108757-cell/flow-video-remake.git .agents/skills/flow-video-remake
```

---

## Quickstart Prompt / 一键复刻提示词示例

Once installed and signed in to `https://flow.google.com/`, paste this into Antigravity:

```text
Use the flow-video-remake skill (Omni 1.2 Flash 720p, full-auto mode) to recreate the first 20 seconds of <video-url-or-local-path> 1:1 and replace the protagonist with a traditional Chinese ink-wash Tancho koi carp:
1. Segment exact cuts, clean corner watermarks, and stage ref_S01..S04 for upload.
2. Prompt me once to upload the staged folder to Google Flow.
3. Generate a 0-credit Nano Banana 2.1 anchor image of the new protagonist.
4. Generate each shot in Video -> Ingredients attaching ONLY ref_S0X.mp4 + the new protagonist image at exact matching durations.
5. Assemble the Scene in Flow, export for 0 credits (no 4K paid upscale), and build the top-and-bottom comparison video + synced HTML viewer.
```

---

## Typical Credit Cost (Google Flow PRO, 20s 4-Shot Remake)

| Step | Model / Action | Credits |
| :--- | :--- | :---: |
| New Protagonist Anchor Image | `Nano Banana 2.1` (`16:9`, `x1`) | **0** |
| 4 Video Shots (`3s + 5s + 6s + 6s = 20s`) | `Omni 1.2 Flash` (`720p`, `x1`) | **60** (`9 + 15 + 18 + 18`) |
| Scene Assembly & Export | Flow `Scenes` -> `Download scene` | **0** |
| **Total** | **20s 720p 1:1 Subject-Swap Remake** | **60 credits** |

---

## Repository Structure

```text
flow-video-remake/
├── SKILL.md                       # Antigravity Skill entrypoint & end-to-end runbook
├── README.md                      # Documentation & quickstart
├── LICENSE                        # MIT License
├── scripts/
│   ├── segment_reference.py       # Cut detection, watermark inpainting & clip/keyframe export
│   └── build_comparison.py        # Top-and-bottom MP4, contact sheet JPG & synced HTML player
└── references/
    └── prompt-patterns.md         # 1:1 & Subject-Swap prompt templates + pitfall fixes
```

---

## License

[MIT](./LICENSE)
