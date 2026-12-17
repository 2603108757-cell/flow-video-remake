# Prompt Patterns & Pitfall Guide (`Omni 1.2 Flash`)

Use these battle-tested prompt templates and guardrails when running 1:1 recreations or Subject-Swap remakes in Google Flow with `Omni 1.2 Flash` (`Video -> Ingredients`).

---

## 1. Template A: 1:1 Exact Recreation Prompt

**Attached Ingredients**: `ref_S0X.mp4` + `ref_S0X_start.png` + `ref_S0X_end.png`

```text
Faithfully recreate the exact composition, timing, camera angles, lighting, and movement of the reference clip 1:1 with no watermark.
0.0-1.5s: <Shot framing, surface/environment, subject appearance, and exact motion for beat 1>.
1.5-3.5s: <Hard cut or camera transition, beat 2 framing and action>.
3.5-5.0s: <Closing transition/match-cut motion leading cleanly into the end frame>.
Audio: <Specific tactile foley + musical instrumentation matching the scene>.
```

### Tips for 1:1 Alignment
- **Break every 5–6s clip into 2–3 timestamped micro-beats** (`0.0-1.5s`, `1.5-3.5s`, `3.5-6.0s`) matching the exact sub-cuts inside `ref_S0X.mp4`.
- **Match duration closely** (`3.0s -> 3s`, `5.4s -> 5s`, `6.0s -> 6s`) so `Omni 1.2 Flash` neither rushes nor pads transitions.
- **Explicitly state `with no watermark`** so no corner text or platform badge is synthesized.

---

## 2. Template B: 1:1 Subject-Swap Prompt

**Attached Ingredients**: `ref_S0X.mp4` + `NEW_SUBJECT_IMG` *(DO NOT attach `ref_S0X_start.png` or `ref_S0X_end.png`!)*

```text
1:1 subject-swap recreation of the reference video with no watermark: keep the EXACT camera angles, timing, micro-cuts, environment, props, lighting, and transitions, but COMPLETELY REPLACE the <old_subject> in every frame with the <new_subject> from the attached image (<key invariant visual traits> — NO <old_subject> anywhere).
STRICT ANATOMY RULE: <Explicit anatomical constraints for stylized mediums>.
0.0-1.5s: <Beat 1 adapted for the new subject in medium/style 1>.
1.5-3.5s: <Beat 2 adapted for the new subject>.
3.5-6.0s: <Closing transition adapted for the new subject>.
Audio: <Tactile foley + music cues>.
```

### Why Removing Original Start/End PNGs Matters
When `ref_S0X_start.png` or `ref_S0X_end.png` is attached alongside `ref_S0X.mp4`, the image tokens anchor the pixel layout of the old subject too strongly, causing hybrid artifacts (e.g., fish body with shrimp legs). Attaching **only `ref_S0X.mp4` + `NEW_SUBJECT_IMG`** lets `Omni 1.2 Flash` extract camera/motion/lighting from the video while transferring identity cleanly from the new anchor image.

---

## 3. Anchor Image Template (`Nano Banana 2.1`, 0 Credits)

Generate the `NEW_SUBJECT_IMG` anchor on a background matching the opening shot of the video so S01 locks seamlessly:

```text
Studio macro overhead photograph of a tiny <art style, e.g., Qi Baishi traditional Chinese ink-wash painting> of a lively <new subject, e.g., miniature calico Tancho koi carp> centered on full-frame <opening background texture, e.g., smooth warm cream xuan rice paper>. <Distinctive invariant traits: color spot, silhouette, tail/fins, eyes>. Clean uncluttered composition, soft warm directional studio lighting, photorealistic texture, 16:9.
```

---

## 4. Real-World Pitfalls & Fixes

| Pitfall | What Goes Wrong | Verified Fix |
| :--- | :--- | :--- |
| **Literal material translation** (`donkey-hide shadow puppet` / 驴皮皮影) | Video model interprets `"donkey"` literally and puts donkey ears/snout on the puppet! | Describe visual material without animal names: `"translucent carved golden-amber leather shadow puppet"` + add a `STRICT ANATOMY RULE` line. |
| **Uniform clip durations** (`5s × 4` when original is `3s + 5.4s + 6s + 6s`) | Every transition drifts 1–2s out of sync with the original video. | Run `segment_reference.py` first to measure exact cut timestamps and set each shot's Flow duration slider individually. |
| **Forgetting watermark cleanup** | Corner watermarks (e.g., `AI生成` or TikTok/Douyin badges) get copied into generated shots. | Pass `--watermark-box x1,y1,x2,y2` to `segment_reference.py` so every uploaded clip and keyframe is cleanly inpainted first. |
| **Accidental paid export** | Clicking `4K Upscaled · 50 credits` spends 50 credits per export. | Use Scene Editor's **`Download scene`** (`下载场景`, 0 credits) or `1080p Upscaled` (0 credits). |
| **Protected-origin upload block** | Browser subagent `setInputFiles` is blocked on `flow.google.com`. | Stage all clean assets into a single `upload_to_flow/` folder, open Flow's `Upload media` dialog, and let the user `Ctrl+A` upload once in 2 seconds. |
