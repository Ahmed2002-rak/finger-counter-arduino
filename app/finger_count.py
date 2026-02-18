"""
Finger Counter (single-hand)

- Uses OpenCV to capture frames from the webcam
- Uses MediaPipe Hands to detect hand landmarks (21 points)
- Counts raised fingers and overlays the count on the video frame

Exit: press ESC
"""

from __future__ import annotations

import argparse

import cv2
import mediapipe as mp


FINGER_TIPS = [8, 12, 16, 20]
THUMB_TIP = 4


def count_fingers(landmarks, hand_label: str) -> int:
    """
    Count raised fingers from MediaPipe hand landmarks.

    Notes:
    - For index/middle/ring/pinky: finger is "up" if tip.y < pip.y (tip above the joint)
    - Thumb is counted using x-direction because it moves sideways
      * Right hand: thumb tip is left of the previous joint (smaller x)
      * Left hand : thumb tip is right of the previous joint (larger x)
    """
    finger_count = 0

    # Thumb (depends on Left/Right)
    if hand_label == "Right":
        if landmarks[THUMB_TIP].x < landmarks[THUMB_TIP - 1].x:
            finger_count += 1
    else:  # Left
        if landmarks[THUMB_TIP].x > landmarks[THUMB_TIP - 1].x:
            finger_count += 1

    # Other fingers (up/down)
    for tip in FINGER_TIPS:
        if landmarks[tip].y < landmarks[tip - 2].y:
            finger_count += 1

    return finger_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Count raised fingers (single hand) using MediaPipe.")
    parser.add_argument("--camera", type=int, default=0, help="Camera index for OpenCV VideoCapture (default: 0).")
    parser.add_argument("--min-det", type=float, default=0.7, help="Min detection confidence (default: 0.7).")
    parser.add_argument("--min-track", type=float, default=0.7, help="Min tracking confidence (default: 0.7).")
    args = parser.parse_args()

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=args.min_det,
        min_tracking_confidence=args.min_track,
    )

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera index {args.camera}")

    prev_count = -1

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)  # selfie view
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        finger_count = 0

        if result.multi_hand_landmarks:
            hand_landmarks = result.multi_hand_landmarks[0]
            lm = hand_landmarks.landmark
            hand_label = result.multi_handedness[0].classification[0].label

            finger_count = count_fingers(lm, hand_label)

            mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        if finger_count != prev_count:
            print("Fingers raised:", finger_count)
            prev_count = finger_count

        cv2.putText(
            frame,
            f"Fingers: {finger_count}",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 255, 0),
            3,
        )

        cv2.imshow("Finger Counter", frame)
        if cv2.waitKey(1) & 0xFF == 27:  # ESC
            break

    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
