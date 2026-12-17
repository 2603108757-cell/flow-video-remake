---
name: flow-video-remake
description: >-
  Replicate a reference video 1:1 or perform a subject-swap remake (e.g., swapping
  the main character/animal while preserving exact camera choreography, cuts, pacing,
  and art-style transitions) in Google Flow (flow.google.com) using Antigravity's
  built-in browser and Omni 1.2 Flash. Use when the user shares a reference video
  (local file or link) and asks to recreate, replicate 1:1, swap the protagonist,
  or produce a side-by-side / top-and-bottom comparison video in Google Flow.
---

# Flow Video Remake (1:1 Replication & Subject-Swap Workflow)

Turn any reference video into a frame-synced **1:1 recreation** or **1:1 Subject-Swap remake** inside **Google Flow** (`https://flow.google.com`) using `Omni 1.2 Flash` (`Video -> Ingredients`), with automated shot segmentation, watermark cleanup, Flow Scene assembly, and synchronized top-and-bottom comparison output.

## Prerequisites

- **Google Flow plugin (`antigravity-flow`)** installed and enabled, with the user signed in to `https://flow.google.com/` inside Antigravity's built-in browser.
- **Python 3.10+** with `opencv-python` (`cv2`), `numpy`, and `Pillow` (`PIL`) installed locally (`pip install opencv-python numpy pillow`).
- Optional: `agent-reach` / `yt-dlp` / `mcporter` if the user provides a social video link instead of a local `.mp4`.

## Two Modes of Operation

| Mode | Ingredients Attached per Shot (`Omni 1.2 Flash`, `Video -> Ingredients`) | When to Use |
| :--- | :--- | :--- |
| **1:1 Exact Remake** | `ref_S0X.mp4` + `ref_S0X_start.png` + `ref_S0X_end.png` | Faithful frame-level replication of the reference video with zero watermark and clean native audio. |
| **1:1 Subject-Swap Remake** | `ref_S0X.mp4` + `NEW_SUBJECT_IMG` *(DO NOT attach `ref_S0X_start/end.png`!)* | Replace the protagonist (e.g., shrimp -> koi carp) while keeping 100% of the reference camera angles, micro-cuts, pacing, sets, lighting, and transitions. |

> **Critical Subject-Swap Rule**: Never attach the original `ref_S0X_start.png` or `ref_S0X_end.png` when swapping the protagonist—those keyframes contain the old subject and will pull `Omni 1.2 Flash` back toward the original character. Attach **only** the reference video segment (`ref_S0X.mp4`) plus the newly generated `NEW_SUBJECT_IMG` anchor.

---

## Workflow

### Step 1: Acquire Reference Video & Inspect Cuts

1. If the user provides a URL (Douyin, YouTube, Bilibili, etc.), download the watermark-free video locally as `reference.mp4`.
2. Watch `reference.mp4` via `read_file` to identify its narrative beats, art-style transitions, audio cues, and whether any corner watermark needs removal.
3. Run [segment_reference.py](./scripts/segment_reference.py) to detect exact hard-cut timestamps and export clean, watermark-removed sub-clips (`ref_S01.mp4`..`ref_S0N.mp4`) plus Start/End PNG keyframes into an `upload_to_flow/` directory:

```bash
python scripts/segment_reference.py \
  --input reference.mp4 \
  --out-dir ./upload_to_flow \
  --max-seconds 20.5 \
  --watermark-box 4,4,118,54
```

- Pass `--cuts 0,3.00,8.38,14.38,20.46` to lock exact manual cut boundaries after inspecting the auto-detected cuts.
- Map each segment's actual duration to `Omni 1.2 Flash`'s integer duration slider (e.g., `3.00s -> 3s`, `5.38s -> 5s`, `6.00s -> 6s`) so total stitched duration matches the original within `< 0.5s`.

### Step 2: Upload Reference Assets to Google Flow (0 Credits)

1. Open `https://flow.google.com/` via the `browser` subagent (`Model: "flash"`), run the Fast-Path Authentication Check, and create/open the project.
2. **Protected-Origin Upload Handoff**: Antigravity's browser sandbox blocks automated `setInputFiles` on `flow.google.com`. Open Flow's `Upload media` dialog in the browser pane and ask the user to press `Ctrl+A` inside `upload_to_flow/` to upload all staged files in one click (0 credits). Wait for user confirmation before proceeding.

### Step 3: Generate New Subject Anchor (Subject-Swap Mode Only, 0 Credits)

When performing a Subject-Swap remake:
1. Switch Flow's composer to **`Image` -> `Nano Banana 2.1` (`16:9`, `x1`)** — verify `0 credits`.
2. Generate one clean, neutral-composition anchor image of the new protagonist matching the opening shot's background and art medium (see [Prompt Patterns](./references/prompt-patterns.md)).
3. Visually verify the generated image before referencing it in video shots.

### Step 4: Check Credits & Generate Shots (`Omni 1.2 Flash`)

1. Switch composer to **`Video` -> `Ingredients`**, **`16:9`**, **`Omni 1.2 Flash`**, **`720p`** (or `360p` for low-cost draft blocking), **`x1`**.
2. Read the live credit indicator (`Generating will use <N> credits`):
   - Typical PRO `720p` rates: `3s = 9`, `5s = 15`, `6s = 18`, `8s = 24` credits (`~60 credits` for a 20s 4-shot sequence).
   - In default `checkpoint` mode, present the per-shot plan and exact credit total to the user before clicking `Start generation`. In `auto` mode, proceed directly.
3. For each shot `S01..SN`:
   - Attach the exact ingredients for your chosen mode (`1:1 Exact` vs `1:1 Subject-Swap`).
   - Set the exact duration matching that segment (`3s`, `5s`, `6s`, etc.).
   - Write a timestamped micro-beat prompt following [Prompt Patterns](./references/prompt-patterns.md), including explicit anatomy constraints to prevent literal-translation artifacts (e.g., never write `"donkey-hide"` for Chinese shadow puppetry).
4. Wait until all shots finish rendering and visually inspect the project grid and any complex-anatomy filmstrips.

### Step 5: Assemble Flow Scene & Free Export (0 Credits)

1. Click `+` -> **`New scene`** in the Flow project and add **only** the newly generated clips in exact left-to-right order (`S01 -> S02 -> ... -> SN`).
2. Verify the total timeline duration matches the reference target and no error badges appear.
3. Click **`Download scene`** (0 credits; **never** select `4K Upscaled · 50 credits` without explicit confirmation) and copy the downloaded `.mp4` to `./outputs/`.

### Step 6: Build Synchronized Comparison Outputs & Audit

Run [build_comparison.py](./scripts/build_comparison.py) to generate three verification deliverables automatically:

```bash
python scripts/build_comparison.py \
  --ref reference.mp4 \
  --gen ./outputs/remake-20s.mp4 \
  --out-dir ./outputs \
  --label "FLOW REMAKE"
```

This outputs:
1. **`compare_top_bottom.mp4`** — Frame-synced top-and-bottom stacked comparison video (`ORIGINAL` top / `REMAKE` bottom with live timestamps).
2. **`compare_sheet.jpg`** — Per-second side-by-side contact sheet for instant visual diffing.
3. **`compare_player.html`** — Zero-dependency interactive local browser player with synced playback, audio-track switching (Original vs Remake vs Mute), `0.25x`/`0.5x`/`1.0x` speed, and `←`/`→` frame stepping.

Finally, inspect `compare_sheet.jpg` and watch the exported `.mp4` via `read_file` to verify timing, transitions, and anatomy before delivering the results to the user.
