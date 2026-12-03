import json
import sys

# Look for the project’s locally installed packages.
sys.path.insert(0, "packages")

import cv2
import numpy as np


def load_markers():
    """Read the clip information and frame markers."""
    with open("markers.json", "r", encoding="utf-8") as file:
        return json.load(file)


def read_frame(video_path, frame_number):
    """Open a video and return one frame."""
    video = cv2.VideoCapture(video_path)

    if not video.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")

    video.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
    success, frame = video.read()
    video.release()

    if not success:
        raise RuntimeError(
            f"Could not read frame {frame_number} from {video_path}"
        )

    return frame


def fit_in_panel(frame, panel_width, panel_height):
    """Resize a frame to fit inside a panel without cropping it."""
    frame_height, frame_width = frame.shape[:2]

    scale = min(
        panel_width / frame_width,
        panel_height / frame_height,
    )

    new_width = int(frame_width * scale)
    new_height = int(frame_height * scale)

    resized = cv2.resize(frame, (new_width, new_height))

    # Create a black panel and center the resized frame inside it.
    panel = np.zeros(
        (panel_height, panel_width, 3),
        dtype=np.uint8,
    )

    x = (panel_width - new_width) // 2
    y = (panel_height - new_height) // 2

    panel[y:y + new_height, x:x + new_width] = resized
    return panel


def add_label(panel, label, frame_number):
    """Add a readable name and frame number."""
    # Dark background behind the text.
    cv2.rectangle(
        panel,
        (0, 0),
        (panel.shape[1], 55),
        (0, 0, 0),
        -1,
    )

    text = f"{label} | frame {frame_number}"

    cv2.putText(
        panel,
        text,
        (12, 36),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )

    return panel

def read_next_frame(video):
    """Read and return the next frame from an open video."""
    success, frame = video.read()

    if not success:
        return None

    return frame 



def main():
    markers = load_markers()

    me = markers["me"]
    athlete = markers["athlete"]

    my_video = cv2.VideoCapture(me["file"])
    athlete_video = cv2.VideoCapture(athlete["file"])

    if not my_video.isOpened() or not athlete_video.isOpened():
        print("Could not open one or both videos.")
        my_video.release()
        athlete_video.release()
        return

    # Start 15 frames before takeoff in each clip.
    frames_before_takeoff = 15

    my_start_frame = me["takeoff_frame"] - frames_before_takeoff
    athlete_start_frame = (athlete["takeoff_frame"] - frames_before_takeoff)

    my_video.set(cv2.CAP_PROP_POS_FRAMES, my_start_frame)
    athlete_video.set(cv2.CAP_PROP_POS_FRAMES, athlete_start_frame)

    panel_width = 400
    panel_height = 700
    offset = 0

    output_path = "first-draft.mp4"
    output_fps = 30
    repeats_per_frame = 3

    writer = cv2.VideoWriter(
        output_path,
        cv2.VideoWriter_fourcc(*"mp4v"),
        output_fps,
        (panel_width * 2, panel_height),
    )

    if not writer.isOpened():
        print("Could not create the output video.")
        my_video.release()
        athlete_video.release()
        return

    print("Playing both clips from takeoff.")
    print("Click the preview window and press Q to quit.")

    while True:
        my_frame = read_next_frame(my_video)
        athlete_frame = read_next_frame(athlete_video)

        # Stop when either clip reaches the end.
        if my_frame is None or athlete_frame is None:
            break

        my_panel = fit_in_panel(
            my_frame,
            panel_width,
            panel_height,
        )
        athlete_panel = fit_in_panel(
            athlete_frame,
            panel_width,
            panel_height,
        )

        add_label(
            my_panel,
            me["label"],
            my_start_frame + offset,
        )
        add_label(
            athlete_panel,
            athlete["label"],
            athlete_start_frame + offset,
        )

        side_by_side = np.hstack((my_panel, athlete_panel))

        for _ in range(repeats_per_frame):
            writer.write(side_by_side)

        cv2.imshow("Synced replay", side_by_side)

        # About 30 frames per second for this initial preview.
        key = cv2.waitKey(33) & 0xFF
        if key == ord("q"):
            break

        
        offset += 1

    # Show each selected moment for one second.
    comparisons = [
        ("HIGHEST HIP", "highest_hip_frame"),
        ("HIGHEST KICKING FOOT", "highest_foot_frame"),
        ("CLEAREST EXTENSION", "extension_frame"),
    ]

    for title, marker_name in comparisons:
        my_selected_frame = read_frame(
            me["file"],
            me[marker_name],
        )
        athlete_selected_frame = read_frame(
            athlete["file"],
            athlete[marker_name],
        )

        my_hold_panel = fit_in_panel(
            my_selected_frame,
            panel_width,
            panel_height,
        )
        athlete_hold_panel = fit_in_panel(
            athlete_selected_frame,
            panel_width,
            panel_height,
        )

        add_label(my_hold_panel, me["label"], me[marker_name])
        add_label(
            athlete_hold_panel,
            athlete["label"],
            athlete[marker_name],
        )

        hold_frame = np.hstack(
            (my_hold_panel, athlete_hold_panel)
        )

        # Add the name of the comparison at the bottom.
        cv2.rectangle(
            hold_frame,
            (0, panel_height - 55),
            (panel_width * 2, panel_height),
            (0, 0, 0),
            -1,
        )

        cv2.putText(
            hold_frame,
            title,
            (20, panel_height - 18),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        hold_seconds = 1

        for _ in range(output_fps * hold_seconds):
            writer.write(hold_frame)

    my_video.release()
    athlete_video.release()
    writer.release()

    print(f"Saved replay to: {output_path}")


if __name__ == "__main__":
    main()