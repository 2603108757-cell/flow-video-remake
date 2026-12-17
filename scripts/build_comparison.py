#!/usr/bin/env python3
"""Build synchronized comparison deliverables for a reference video vs Google Flow remake:
1. compare_top_bottom.mp4 — stacked vertical video (Original top / Remake bottom)
2. compare_sheet.jpg      — per-second side-by-side contact sheet
3. compare_player.html    — local interactive synced viewer with audio toggle & frame stepping

Dependencies:
    pip install opencv-python numpy pillow
"""

import argparse
import json
import os

import cv2
import numpy as np
from PIL import Image, ImageDraw


HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>1:1 Synced Comparison — Original vs __LABEL__</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: #111; color: #eee; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      display: flex; flex-direction: column; align-items: center; padding: 14px; gap: 10px;
    }
    .bar {
      width: 100%; max-width: 960px; display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
      background: #1e1e1e; padding: 10px 14px; border-radius: 10px; border: 1px solid #333;
    }
    button, select {
      background: #2c2c2c; color: #fff; border: 1px solid #444; border-radius: 6px;
      padding: 6px 11px; cursor: pointer; font-size: 13px;
    }
    button:hover, select:hover { background: #3a3a3a; }
    input[type="range"] { flex: 1; min-width: 160px; accent-color: #38bdf8; }
    .time { font-variant-numeric: tabular-nums; font-size: 13px; color: #93c5fd; min-width: 105px; text-align: right; }
    .stack { width: 100%; max-width: 960px; display: flex; flex-direction: column; gap: 6px; }
    .pane { position: relative; width: 100%; background: #000; border-radius: 8px; overflow: hidden; border: 1px solid #333; }
    video { width: 100%; display: block; max-height: 41vh; object-fit: contain; background: #000; }
    .badge {
      position: absolute; top: 10px; right: 10px; padding: 4px 10px; border-radius: 6px;
      font-size: 12px; font-weight: 700; background: rgba(0,0,0,0.75); pointer-events: none;
    }
    .badge.ref { color: #fde047; border: 1px solid rgba(253,224,71,0.45); }
    .badge.gen { color: #4ade80; border: 1px solid rgba(74,222,128,0.5); }
  </style>
</head>
<body>
  <div class="bar">
    <button id="playBtn">Play / Pause</button>
    <button id="prevBtn">&lt; -1 Frame</button>
    <button id="nextBtn">+1 Frame &gt;</button>
    <input id="seek" type="range" min="0" max="__DUR__" step="0.02" value="0" />
    <span class="time" id="timeLbl">00.00 / __DUR__s</span>
    <select id="speedSel" title="Playback Speed">
      <option value="0.25">0.25x</option>
      <option value="0.5">0.5x</option>
      <option value="1" selected>1.0x</option>
    </select>
    <select id="audioSel" title="Audio Track">
      <option value="gen" selected>Audio: __LABEL__</option>
      <option value="ref">Audio: Original</option>
      <option value="none">Muted</option>
    </select>
  </div>

  <div class="stack">
    <div class="pane">
      <video id="vRef" src="__REF_SRC__" playsinline preload="auto"></video>
      <div class="badge ref">TOP: ORIGINAL (00:00 - __DUR__s)</div>
    </div>
    <div class="pane">
      <video id="vGen" src="__GEN_SRC__" playsinline preload="auto"></video>
      <div class="badge gen">BOTTOM: __LABEL__ (__DUR__s)</div>
    </div>
  </div>

  <script>
    const MAX_T = __DUR__;
    const vRef = document.getElementById('vRef');
    const vGen = document.getElementById('vGen');
    const playBtn = document.getElementById('playBtn');
    const seek = document.getElementById('seek');
    const timeLbl = document.getElementById('timeLbl');
    const speedSel = document.getElementById('speedSel');
    const audioSel = document.getElementById('audioSel');

    function applyAudio() {
      const m = audioSel.value;
      vRef.muted = (m !== 'ref');
      vGen.muted = (m !== 'gen');
    }
    applyAudio();
    audioSel.onchange = applyAudio;

    speedSel.onchange = () => {
      const r = parseFloat(speedSel.value);
      vRef.playbackRate = r;
      vGen.playbackRate = r;
    };

    function syncTo(t) {
      t = Math.max(0, Math.min(MAX_T, t));
      vRef.currentTime = t;
      vGen.currentTime = t;
      seek.value = t;
      timeLbl.textContent = `${t.toFixed(2).padStart(5, '0')} / ${MAX_T.toFixed(2)}s`;
    }

    playBtn.onclick = () => {
      if (vGen.paused) {
        if (vGen.currentTime >= MAX_T - 0.05) syncTo(0);
        vRef.currentTime = vGen.currentTime;
        vRef.play();
        vGen.play();
      } else {
        vRef.pause();
        vGen.pause();
      }
    };

    document.getElementById('prevBtn').onclick = () => { vRef.pause(); vGen.pause(); syncTo(vGen.currentTime - 1/24); };
    document.getElementById('nextBtn').onclick = () => { vRef.pause(); vGen.pause(); syncTo(vGen.currentTime + 1/24); };
    seek.oninput = () => syncTo(parseFloat(seek.value));

    vGen.ontimeupdate = () => {
      const t = vGen.currentTime;
      if (t >= MAX_T) { syncTo(0); return; }
      if (Math.abs(vRef.currentTime - t) > 0.12) vRef.currentTime = t;
      seek.value = t;
      timeLbl.textContent = `${t.toFixed(2).padStart(5, '0')} / ${MAX_T.toFixed(2)}s`;
    };

    document.addEventListener('keydown', (e) => {
      if (e.code === 'Space') { e.preventDefault(); playBtn.click(); }
      if (e.code === 'ArrowLeft') { e.preventDefault(); document.getElementById('prevBtn').click(); }
      if (e.code === 'ArrowRight') { e.preventDefault(); document.getElementById('nextBtn').click(); }
    });
  </script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Build top-and-bottom comparison MP4, contact sheet JPG, and synced HTML player."
    )
    parser.add_argument("--ref", required=True, help="Path to original reference .mp4")
    parser.add_argument("--gen", required=True, help="Path to Google Flow remake .mp4")
    parser.add_argument("--out-dir", required=True, help="Output directory")
    parser.add_argument("--label", default="FLOW REMAKE", help="Short label for the bottom remake video")
    parser.add_argument("--width", type=int, default=960, help="Output width for stacked MP4 (default 960)")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    cap_r = cv2.VideoCapture(args.ref)
    cap_g = cv2.VideoCapture(args.gen)
    if not cap_r.isOpened() or not cap_g.isOpened():
        raise SystemExit("Failed to open input videos.")

    fps_g = cap_g.get(cv2.CAP_PROP_FPS) or 24.0
    n_g = int(cap_g.get(cv2.CAP_PROP_FRAME_COUNT))
    n_r = int(cap_r.get(cv2.CAP_PROP_FRAME_COUNT))
    total_frames = min(n_r, n_g)
    dur = total_frames / fps_g

    w_out = args.width
    h_out = int(round(w_out * 9 / 16))
    bar = 6
    sep = np.full((bar, w_out, 3), 25, dtype=np.uint8)

    out_mp4 = os.path.join(args.out_dir, "compare_top_bottom.mp4")
    out_jpg = os.path.join(args.out_dir, "compare_sheet.jpg")
    out_html = os.path.join(args.out_dir, "compare_player.html")

    vw = cv2.VideoWriter(out_mp4, cv2.VideoWriter_fourcc(*"mp4v"), fps_g, (w_out, h_out * 2 + bar))

    tw, th = 320, 180
    sheet_secs = max(1, int(np.ceil(dur)))
    sheet = Image.new("RGB", (tw * 2 + 20, th * sheet_secs), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    captured = set()

    for i in range(total_frames):
        ok_r, fr = cap_r.read()
        ok_g, fg = cap_g.read()
        if not ok_r or not ok_g:
            break
        t = i / fps_g
        s = int(t)
        if s < sheet_secs and s not in captured and (t - s) >= 0.2:
            captured.add(s)
            ir = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS)
            ig = Image.fromarray(cv2.cvtColor(fg, cv2.COLOR_BGR2RGB)).resize((tw, th), Image.LANCZOS)
            sheet.paste(ir, (0, s * th))
            sheet.paste(ig, (tw + 20, s * th))
            draw.rectangle([0, s * th, 82, s * th + 20], fill=(0, 0, 0))
            draw.text((4, s * th + 4), f"REF {s:02d}s", fill=(255, 255, 0))
            draw.rectangle([tw + 20, s * th, tw + 130, s * th + 20], fill=(0, 0, 0))
            draw.text((tw + 24, s * th + 4), f"NEW {s:02d}s", fill=(80, 255, 140))

        fr_s = cv2.resize(fr, (w_out, h_out), interpolation=cv2.INTER_AREA)
        fg_s = cv2.resize(fg, (w_out, h_out), interpolation=cv2.INTER_AREA)
        cv2.rectangle(fr_s, (w_out - 280, 10), (w_out - 10, 44), (0, 0, 0), -1)
        cv2.putText(
            fr_s, f"ORIGINAL  {t:05.2f}s", (w_out - 268, 34),
            cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 230, 255), 2, cv2.LINE_AA
        )
        cv2.rectangle(fg_s, (w_out - 280, 10), (w_out - 10, 44), (0, 0, 0), -1)
        cv2.putText(
            fg_s, f"{args.label[:10]:<10}{t:05.2f}s", (w_out - 268, 34),
            cv2.FONT_HERSHEY_SIMPLEX, 0.68, (80, 255, 140), 2, cv2.LINE_AA
        )
        vw.write(np.vstack([fr_s, sep, fg_s]))

    vw.release()
    cap_r.release()
    cap_g.release()
    sheet.save(out_jpg, quality=88)

    ref_rel = os.path.relpath(os.path.abspath(args.ref), os.path.abspath(args.out_dir)).replace("\\", "/")
    gen_rel = os.path.relpath(os.path.abspath(args.gen), os.path.abspath(args.out_dir)).replace("\\", "/")
    html = (
        HTML_TEMPLATE.replace("__LABEL__", args.label)
        .replace("__DUR__", f"{dur:.2f}")
        .replace("__REF_SRC__", ref_rel)
        .replace("__GEN_SRC__", gen_rel)
    )
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(html)

    print(
        json.dumps(
            {
                "duration_sec": round(dur, 2),
                "stacked_mp4": out_mp4,
                "contact_sheet": out_jpg,
                "html_player": out_html,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
