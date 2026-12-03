# 1080 Kick Analysis

A local Python project that compares my 1080 taekwondo kick with Jang Un Tae’s. The replay aligns both clips at takeoff, plays them side by side in slow motion, and holds each athlete’s selected peak hip, peak kicking-foot, and clearest extension frames.

## Run locally

Open a terminal in this folder. Install the Python dependencies:

```powershell
python -m pip install --target packages opencv-python numpy
```

Supply your own footage. Save the clips as `me.mp4` and `athlete.mp4`, or change the filenames and labels in `markers.json`. The included markers describe the original comparison and should be updated for different footage.

```powershell
python inspect_frames.py me.mp4
python inspect_frames.py athlete.mp4
python render_replay.py
```

Use A and D to step one frame, W and S to step ten frames, and Q to quit the frame viewer. Record the zero-based frame numbers in `markers.json`. Let the renderer finish to save `first-draft.mp4`.

The markers are hand-selected. The separate camera views support visual comparison, but do not establish a common physical height scale.

## Hand-traced replay

`first-post.mp4` shows the synced kicks followed by four hand-traced comparisons. To recreate it with the original clips and `first-draft.mp4`, run:

```powershell
python -m pip install --target packages imageio-ffmpeg
python trace_preview.py
```

The trace coordinates are specific to the original footage.
