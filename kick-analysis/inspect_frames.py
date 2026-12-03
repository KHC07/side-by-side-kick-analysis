import argparse
import sys

# The project packages were installed in the local "packages" folder.
sys.path.insert(0, "packages")

import cv2


def main():
    parser = argparse.ArgumentParser(
        description="View a video one frame at a time."
    )
    parser.add_argument("video", help="Path to the video file")
    args = parser.parse_args()

    video = cv2.VideoCapture(args.video)

    if not video.isOpened():
        print(f"Could not open video: {args.video}")
        return

    total_frames = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_number = 0

    print(f"Opened: {args.video}")
    print(f"Frames: {total_frames}")
    print()
    print("Controls:")
    print("  D = next frame")
    print("  A = previous frame")
    print("  W = forward 10 frames")
    print("  S = backward 10 frames")
    print("  Q = quit")


    def print_clicked_point(event, x, y, flags, param):
        if event == cv2.EVENT_LBUTTONDOWN:
            print(f"Frame {frame_number}: x={x}, y={y}")

    cv2.namedWindow("Frame viewer")
    cv2.setMouseCallback("Frame viewer", print_clicked_point)

    
    while True:
        video.set(cv2.CAP_PROP_POS_FRAMES, frame_number)
        success, frame = video.read()

        if not success:
            print(f"Could not read frame {frame_number}")
            break

        # Make large phone videos fit on the screen while preserving shape.
        height, width = frame.shape[:2]
        scale = min(900 / height, 700 / width, 1.0)
        display_width = int(width * scale)
        display_height = int(height * scale)

        display = cv2.resize(
            frame,
            (display_width, display_height),
        )

        text = f"Frame {frame_number} / {total_frames - 1}"

        cv2.putText(
            display,
            text,
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA,
        )

        cv2.imshow("Frame viewer", display)
        key = cv2.waitKey(0) & 0xFF

        if key == ord("q"):
            break
        elif key == ord("d"):
            frame_number += 1
        elif key == ord("a"):
            frame_number -= 1
        elif key == ord("w"):
            frame_number += 10
        elif key == ord("s"):
            frame_number -= 10

        # Keep the frame number within the video.
        frame_number = max(0, min(frame_number, total_frames - 1))

    video.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()