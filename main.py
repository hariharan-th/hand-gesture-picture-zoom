"""Zoom an image with two hands using OpenCV and cvzone."""

from __future__ import annotations

import argparse
from pathlib import Path

import cv2
import numpy as np
from cvzone.HandTrackingModule import HandDetector


def make_demo_image(width: int = 800, height: int = 600) -> np.ndarray:
    """Create a sample image so the project runs even without a photo argument."""
    image = np.full((height, width, 3), (35, 35, 35), dtype=np.uint8)
    cv2.rectangle(image, (90, 90), (710, 510), (70, 125, 185), 5)
    cv2.circle(image, (400, 300), 115, (60, 205, 130), -1)
    cv2.circle(image, (400, 300), 72, (35, 35, 35), 8)
    cv2.putText(image, "HAND GESTURE ZOOM", (125, 155), cv2.FONT_HERSHEY_SIMPLEX,
                1.25, (245, 245, 245), 3, cv2.LINE_AA)
    cv2.putText(image, "Pinch fingers together / apart", (150, 465),
                cv2.FONT_HERSHEY_SIMPLEX, 0.9, (245, 245, 245), 2, cv2.LINE_AA)
    return image


def overlay_centered(frame: np.ndarray, image: np.ndarray, center: tuple[int, int],
                     scale: float) -> None:
    """Resize and draw the image centered at a point, clipping at frame edges."""
    frame_h, frame_w = frame.shape[:2]
    image_h, image_w = image.shape[:2]
    new_w = max(1, int(image_w * scale))
    new_h = max(1, int(image_h * scale))

    # Keep resizing bounded so moving hands close together cannot allocate a huge image.
    resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA if scale < 1 else cv2.INTER_LINEAR)
    cx, cy = center
    left, top = cx - new_w // 2, cy - new_h // 2
    right, bottom = left + new_w, top + new_h

    dst_left, dst_top = max(0, left), max(0, top)
    dst_right, dst_bottom = min(frame_w, right), min(frame_h, bottom)
    if dst_left >= dst_right or dst_top >= dst_bottom:
        return

    src_left, src_top = dst_left - left, dst_top - top
    src_right = src_left + (dst_right - dst_left)
    src_bottom = src_top + (dst_bottom - dst_top)
    frame[dst_top:dst_bottom, dst_left:dst_right] = resized[src_top:src_bottom, src_left:src_right]


def pinch_info(hand: dict) -> tuple[bool, tuple[int, int], tuple[int, int]]:
    """Return whether thumb and index tips are pinched, relative to palm size."""
    landmarks = hand["lmList"]
    thumb_tip = (int(landmarks[4][0]), int(landmarks[4][1]))
    index_tip = (int(landmarks[8][0]), int(landmarks[8][1]))
    palm_width = float(np.linalg.norm(
        np.array(landmarks[5][:2], dtype=float) - np.array(landmarks[17][:2], dtype=float)
    ))
    tip_gap = float(np.linalg.norm(np.array(thumb_tip, dtype=float) - np.array(index_tip, dtype=float)))
    # Relative threshold works better than a fixed pixel distance as hands move nearer/farther.
    is_pinching = palm_width > 1 and tip_gap / palm_width < 0.38
    return is_pinching, thumb_tip, index_tip


def main() -> None:
    parser = argparse.ArgumentParser(description="Zoom a picture with two-hand gestures.")
    parser.add_argument("image", nargs="?", help="Optional path to the picture to zoom")
    parser.add_argument("--camera", type=int, default=0, help="Webcam device number (default: 0)")
    args = parser.parse_args()

    if args.image:
        picture = cv2.imread(str(Path(args.image).expanduser()))
        if picture is None:
            raise SystemExit(f"Couldn't open image: {args.image}")
    else:
        picture = make_demo_image()

    # Limit the source dimensions while preserving its aspect ratio.
    h, w = picture.shape[:2]
    ratio = min(1.0, 900 / max(w, h))
    if ratio < 1.0:
        picture = cv2.resize(picture, (int(w * ratio), int(h * ratio)), interpolation=cv2.INTER_AREA)

    camera = cv2.VideoCapture(args.camera)
    if not camera.isOpened():
        raise SystemExit("Couldn't open the webcam. Check that it is connected and not being used by another app.")

    detector = HandDetector(detectionCon=0.7, maxHands=2)
    scale = 0.45
    base_distance: float | None = None
    base_scale = scale
    zoom_sensitivity = 0.005
    center: tuple[int, int] | None = None

    print("Pinch thumb and index finger on BOTH hands to activate control.")
    print("Keep pinching: move hands apart/together to zoom, and move both to move the picture.")
    print("Press Q or Esc to quit.")

    try:
        while True:
            ok, camera_frame = camera.read()
            if not ok:
                print("Couldn't read a frame from the webcam.")
                break
            camera_frame = cv2.flip(camera_frame, 1)
            hands, camera_frame = detector.findHands(camera_frame, draw=True, flipType=False)

            pinch_active = False
            pinch_points: list[tuple[int, int]] = []
            if len(hands) >= 2:
                first, second = hands[0], hands[1]
                first_pinched, first_thumb, first_index = pinch_info(first)
                second_pinched, second_thumb, second_index = pinch_info(second)
                pinch_active = first_pinched and second_pinched
                pinch_points = [first_thumb, first_index, second_thumb, second_index]

                if pinch_active:
                    p1 = first["center"]
                    p2 = second["center"]
                    distance = float(np.linalg.norm(np.array(p1, dtype=float) - np.array(p2, dtype=float)))
                    center = (int((p1[0] + p2[0]) / 2), int((p1[1] + p2[1]) / 2))
                    if base_distance is None:
                        base_distance = distance
                        base_scale = scale
                    # A direct distance change makes zoom more noticeable than a ratio
                    # when the hands begin far apart. Smooth the response to reduce jitter.
                    target_scale = float(np.clip(base_scale + (distance - base_distance) * zoom_sensitivity,
                                                 0.2, 1.8))
                    scale += (target_scale - scale) * 0.35
                else:
                    base_distance = None
            else:
                base_distance = None

            if center is None:
                center = (camera_frame.shape[1] // 2, camera_frame.shape[0] // 2)
            overlay_centered(camera_frame, picture, center, scale)

            # Draw pinch tips on top of the image so the user can see the active gesture.
            if pinch_active:
                for point in pinch_points:
                    cv2.circle(camera_frame, point, 9, (80, 255, 100), -1, cv2.LINE_AA)
                for thumb, index in ((pinch_points[0], pinch_points[1]),
                                     (pinch_points[2], pinch_points[3])):
                    cv2.line(camera_frame, thumb, index, (40, 220, 255), 2, cv2.LINE_AA)

            cv2.rectangle(camera_frame, (8, 8), (camera_frame.shape[1] - 8, 76), (25, 25, 25), -1)
            status = ("PINCH ACTIVE: hands move = picture moves; apart/together = zoom"
                      if pinch_active else "Pinch thumb + index on BOTH hands to activate")
            cv2.putText(camera_frame, status,
                        (20, 35), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (255, 255, 255), 2, cv2.LINE_AA)
            cv2.putText(camera_frame, f"Zoom: {scale:.2f}x   |   Q: quit",
                        (20, 63), cv2.FONT_HERSHEY_SIMPLEX, 0.58, (120, 255, 170), 2, cv2.LINE_AA)
            cv2.imshow("Hand Gesture Picture Zoom", camera_frame)

            key = cv2.waitKey(1) & 0xFF
            if key in (ord("q"), 27):
                break
    finally:
        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()

