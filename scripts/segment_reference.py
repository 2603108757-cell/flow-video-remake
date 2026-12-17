#!/usr/bin/env python3
"""Detect scene cuts in a reference video, remove an optional corner watermark,
and export clean sub-clips plus Start/End PNG keyframes ready for Google Flow.

Dependencies:
    pip install opencv-python numpy pillow
"""

import argparse
import json
import os
from typing import List, Optional, Tuple

import cv2
import numpy as np


def detect_cuts(
    cap: cv2.VideoCapture,
    fps: float,
    max_seconds: float,
    threshold: float = 0.55,
    min_gap: float = 1.0,
) -> List[float]:
    """Detect hard scene cuts via HSV histogram correlation."""
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    limit = min(total_frames, int(max_seconds * fps)) if max_seconds > 0 else total_frames
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    prev_hist = None
    cuts = [0.0]
    for fi in range(limit):
        ok, frame = cap.read()
        if not ok:
            break
        hsv = cv2.cvtColor(cv2.resize(frame, (160, 90)), cv2.COLOR_BGR2HSV)
        hist = cv2.calcHist([hsv], [0, 1], None, [32, 32], [0, 180, 0, 256])
        cv2.normalize(hist, hist)
        if prev_hist is not None:
            corr = cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL)
            t = fi / fps
            if corr < threshold and (t - cuts[-1]) >= min_gap:
                cuts.append(round(t, 3))
        prev_hist = hist

    end_t = round(limit / fps, 3)
    if end_t - cuts[-1] >= 0.5:
        cuts.append(end_t)
    return cuts


def parse_box(box_str: Optional[str]) -> Optional[Tuple[int, int, int, int]]:
    if not box_str:
        return None
    parts = [int(x.strip()) for x in box_str.split(",")]
    if len(parts) != 4:
        raise ValueError("--watermark-box must be 'x1,y1,x2,y2'")
    return parts[0], parts[1], parts[2], parts[3]


def build_mask(h: int, w: int, box: Optional[Tuple[int, int, int, int]]) -> Optional[np.ndarray]:
    if not box:
        return None
    x1, y1, x2, y2 = box
    x1, x2 = max(0, x1), min(w, x2)
    y1, y2 = max(0, y1), min(h, y2)
    mask = np.zeros((h, w), dtype=np.uint8)
    mask[y1:y2, x1:x2] = 255
    return mask


def suggest_flow_seconds(duration: float) -> int:
    """Round clip duration to Google Flow Omni 1.2 Flash integer slider (3..15s)."""
    return max(3, min(15, int(round(duration))))


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Segment a reference video into clean Google Flow reference clips and keyframes."
    )
    parser.add_argument("--input", required=True, help="Path to source reference .mp4 video")
    parser.add_argument("--out-dir", required=True, help="Output directory (e.g. ./upload_to_flow)")
    parser.add_argument(
        "--max-seconds",
        type=float,
        default=0.0,
        help="Optional max duration in seconds to process (0 = full video)",
    )
    parser.add_argument(
        "--cuts",
        default="",
        help="Comma-separated manual cut timestamps in seconds, e.g. '0,3.0,8.38,14.38,20.46'",
    )
    parser.add_argument(
        "--threshold",
        type=float,
        default=0.55,
        help="HSV histogram correlation threshold for auto cut detection (lower = stricter)",
    )
    parser.add_argument(
        "--min-gap",
        type=float,
        default=1.5,
        help="Minimum seconds between auto-detected cuts",
    )
    parser.add_argument(
        "--watermark-box",
        default="",
        help="Optional 'x1,y1,x2,y2' box to inpaint out (e.g. '4,4,118,54' for top-left badge)",
    )
    parser.add_argument(
        "--detect-only",
        action="store_true",
        help="Only print detected cut timestamps without exporting clips",
    )
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.input)
    if not cap.isOpened():
        raise SystemExit(f"Failed to open video: {args.input}")

    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    print(f"Input: {w}x{h} @ {fps:.3f} fps ({total_frames} frames, {total_frames/fps:.2f}s)")

    if args.cuts.strip():
        cuts = [float(x.strip()) for x in args.cuts.split(",") if x.strip()]
    else:
        cuts = detect_cuts(cap, fps, args.max_seconds, args.threshold, args.min_gap)

    print("Cut timestamps (s):", ", ".join(f"{c:.2f}" for c in cuts))
    if args.detect_only:
        cap.release()
        return

    os.makedirs(args.out_dir, exist_ok=True)
    mask = build_mask(h, w, parse_box(args.watermark_box or None))
    manifest = []

    for idx in range(len(cuts) - 1):
        t_start, t_end = cuts[idx], cuts[idx + 1]
        f_start = max(0, int(round(t_start * fps)))
        f_end = min(total_frames - 1, int(round(t_end * fps)) - 1)
        if f_end <= f_start:
            continue

        name = f"ref_S{idx + 1:02d}"
        mp4_path = os.path.join(args.out_dir, f"{name}.mp4")
        start_png = os.path.join(args.out_dir, f"{name}_start.png")
        end_png = os.path.join(args.out_dir, f"{name}_end.png")

        vw = cv2.VideoWriter(mp4_path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
        cap.set(cv2.CAP_PROP_POS_FRAMES, f_start)

        for fi in range(f_start, f_end + 1):
            ok, frame = cap.read()
            if not ok:
                break
            if mask is not None:
                frame = cv2.inpaint(frame, mask, 5, cv2.INPAINT_TELEA)
            vw.write(frame)
            if fi == f_start:
                cv2.imwrite(start_png, frame)
            if fi == f_end:
                cv2.imwrite(end_png, frame)
        vw.release()

        dur = (f_end - f_start + 1) / fps
        flow_sec = suggest_flow_seconds(dur)
        manifest.append(
            {
                "shot": f"S{idx + 1:02d}",
                "video": os.path.basename(mp4_path),
                "start_frame": os.path.basename(start_png),
                "end_frame": os.path.basename(end_png),
                "start_sec": round(t_start, 3),
                "end_sec": round(t_end, 3),
                "duration_sec": round(dur, 3),
                "suggested_flow_seconds": flow_sec,
            }
        )
        print(
            f"  {name}: {t_start:.2f}s -> {t_end:.2f}s ({dur:.2f}s) "
            f"| Flow slider: {flow_sec}s | {os.path.getsize(mp4_path):,} bytes"
        )

    manifest_path = os.path.join(args.out_dir, "segments_manifest.json")
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)
    print(f"Saved manifest: {manifest_path}")
    cap.release()


if __name__ == "__main__":
    main()
