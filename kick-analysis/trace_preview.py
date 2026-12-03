"""Export the synced replay followed by the original hand-traced poses."""
import subprocess

from render_replay import add_label, cv2, fit_in_panel, read_frame

import imageio_ffmpeg
import numpy as np


MY_POSES = {
    46: [(275, 448), (279, 559), (297, 626), (312, 673)],
    56: [(290, 345), (243, 413), (181, 481), (206, 521)],
    65: [(303, 445), (308, 371), (185, 369), (165, 309)],
    68: [(310, 561), (377, 443), (460, 370), (516, 349)],
}
JANG_POSES = {
    70: [(267, 446), (251, 556), (257, 650), (274, 700)],
    80: [(244, 293), (183, 389), (75, 436), (81, 481)],
    89: [(238, 447), (293, 316), (364, 189), (424, 219)],
}


def trace_panel(filename, number, points, color, label):
    frame = read_frame(filename, number)
    height, width = frame.shape[:2]
    scale = min(900 / height, 700 / width, 1.0)
    frame = cv2.resize(frame, (int(width * scale), int(height * scale)))
    for start, end in zip(points, points[1:]):
        cv2.line(frame, start, end, color, 5, cv2.LINE_AA)
    for point in points:
        cv2.circle(frame, point, 7, color, -1, cv2.LINE_AA)
    panel = fit_in_panel(frame, 400, 645)
    add_label(panel, label, number)
    return panel


def main():
    replay = cv2.VideoCapture("first-draft.mp4")
    fps = round(replay.get(cv2.CAP_PROP_FPS))
    # The draft ends with three one-second comparison holds.
    moving_frames = int(replay.get(cv2.CAP_PROP_FRAME_COUNT)) - 3 * fps
    if fps <= 0 or moving_frames <= 0:
        replay.release()
        raise RuntimeError("Run render_replay.py to create first-draft.mp4 first.")

    command = [
        imageio_ffmpeg.get_ffmpeg_exe(), "-y", "-loglevel", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "800x700",
        "-r", str(fps), "-i", "pipe:0",
        "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", "first-post.mp4",
    ]
    try:
        with subprocess.Popen(command, stdin=subprocess.PIPE) as encoder:
            with encoder.stdin as pipe:
                for _ in range(moving_frames):
                    ok, frame = replay.read()
                    if not ok or frame.shape != (700, 800, 3):
                        raise RuntimeError("Unexpected frame in first-draft.mp4.")
                    pipe.write(frame.tobytes())

                for mine, jang, title, seconds in [
                    (46, 70, "TAKEOFF", 0.75),
                    (56, 80, "+10 FRAMES AFTER TAKEOFF", 0.75),
                    (65, 89, "+19 FRAMES AFTER TAKEOFF", 0.75),
                    (68, 89, "CLEAREST EXTENSION FOR EACH ATHLETE", 1.5),
                ]:
                    left = trace_panel("me.mp4", mine, MY_POSES[mine], (255, 255, 0), "me")
                    right = trace_panel(
                        "athlete.mp4", jang, JANG_POSES[jang], (0, 170, 255), "JANG UN TAE",
                    )
                    footer = np.zeros((55, 800, 3), dtype=np.uint8)
                    cv2.putText(
                        footer, title, (20, 36), cv2.FONT_HERSHEY_SIMPLEX,
                        0.75, (255, 255, 255), 2, cv2.LINE_AA,
                    )
                    frame_bytes = np.vstack((np.hstack((left, right)), footer)).tobytes()
                    for _ in range(round(fps * seconds)):
                        pipe.write(frame_bytes)
            if encoder.wait() != 0:
                raise RuntimeError("FFmpeg could not export first-post.mp4.")
    finally:
        replay.release()
    print("Saved first-post.mp4")


if __name__ == "__main__":
    main()
