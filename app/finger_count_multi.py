"""
Finger Counter (multi-hand)

- Detects up to N hands
- Counts fingers per hand and shows a total on screen

Exit: press ESC
"""

from __future__ import annotations

import argparse

import cv2
import mediapipe as mp


FINGER_TIPS = [8, 12, 16, 20]
THUMB_TIP = 4


def count_fingers(landmarks, hand_label: str) -> int:
    """Same logic as the single-hand version; see `app/finger_count.py` for details."""
    finger_count = 0

    if hand_label == "Right":
        if landmarks[THUMB_TIP].x < landmarks[THUMB_TIP - 1].x:
            finger_count += 1
    else:
        if landmarks[THUMB_TIP].x > landmarks[THUMB_TIP - 1].x:
            finger_count += 1

    for tip in FINGER_TIPS:
        if landmarks[tip].y < landmarks[tip - 2].y:
            finger_count += 1

    return finger_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Count raised fingers for multiple hands using MediaPipe.")
    parser.add_argument("--camera", type=int, default=0, help="Camera index for OpenCV VideoCapture (default: 0).")
    parser.add_argument("--max-hands", type=int, default=3, help="Max number of hands to detect (default: 3).")
    parser.add_argument("--min-det", type=float, default=0.7, help="Min detection confidence (default: 0.7).")
    parser.add_argument("--min-track", type=float, default=0.7, help="Min tracking confidence (default: 0.7).")
    args = parser.parse_args()

    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils

    hands = mp_hands.Hands(
        max_num_hands=args.max_hands,
        min_detection_confidence=args.min_det,
        min_tracking_confidence=args.min_track,
    )

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open camera index {args.camera}")

    prev_total = -1

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        result = hands.process(rgb)

        counts = []
        total = 0

        if result.multi_hand_landmarks:
            for i, hand_landmarks in enumerate(result.multi_hand_landmarks):
                lm = hand_landmarks.landmark
                hand_label = result.multi_handedness[i].classification[0].label

                c = count_fingers(lm, hand_label)
                counts.append(c)
                total += c

                mp_draw.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

        if total != prev_total:
            print("Per-hand:", counts, "| Total:", total)
            prev_total = total

        cv2.putText(
            frame,
            f"Hands: {len(counts)}   Total fingers: {total}",
            (20, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.0,
            (0, 255, 0),
            2,
        )

        cv2.imshow("Finger Counter (Multi)", frame)
        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
