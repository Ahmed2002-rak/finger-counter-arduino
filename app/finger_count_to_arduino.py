"""
Finger Counter → Arduino (Serial)

Reads finger count from webcam (MediaPipe) and sends it to Arduino over Serial as a single ASCII digit '0'..'5'.

Example:
  python app/finger_count_to_arduino.py --port COM11 --baud 9600

Exit: press ESC
"""

from __future__ import annotations

import argparse
import time

import cv2
import mediapipe as mp
import serial


FINGER_TIPS = [8, 12, 16, 20]
THUMB_TIP = 4


def count_fingers(landmarks, hand_label: str) -> int:
    """Count raised fingers; supports both Left and Right hands."""
    finger_count = 0

    # Thumb
    if hand_label == "Right":
        if landmarks[THUMB_TIP].x < landmarks[THUMB_TIP - 1].x:
            finger_count += 1
    else:
        if landmarks[THUMB_TIP].x > landmarks[THUMB_TIP - 1].x:
            finger_count += 1

    # Other fingers
    for tip in FINGER_TIPS:
        if landmarks[tip].y < landmarks[tip - 2].y:
            finger_count += 1

    return finger_count


def main() -> int:
    parser = argparse.ArgumentParser(description="Send finger count to Arduino over Serial.")
    parser.add_argument("--port", required=True, help="Serial port (Windows: COM11, Linux/macOS: /dev/ttyUSB0, etc.)")
    parser.add_argument("--baud", type=int, default=9600, help="Baud rate (default: 9600). Must match Arduino sketch.")
    parser.add_argument("--camera", type=int, default=0, help="Camera index (default: 0).")
    parser.add_argument("--min-det", type=float, default=0.7, help="Min detection confidence (default: 0.7).")
    parser.add_argument("--min-track", type=float, default=0.7, help="Min tracking confidence (default: 0.7).")
    args = parser.parse_args()

    # --- Serial ---
    try:
        arduino = serial.Serial(args.port, args.baud, timeout=1)
    except serial.SerialException as e:
        raise SystemExit(f"[Serial] Could not open {args.port}: {e}") from e

    time.sleep(2)  # allow Arduino to reset after opening the port

    # --- MediaPipe ---
    mp_hands = mp.solutions.hands
    mp_draw = mp.solutions.drawing_utils
    hands = mp_hands.Hands(
        max_num_hands=1,
        min_detection_confidence=args.min_det,
        min_tracking_confidence=args.min_track,
    )

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        arduino.close()
        raise SystemExit(f"Could not open camera index {args.camera}")

    prev_count = -1  # avoid spamming Serial

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break

            frame = cv2.flip(frame, 1)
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
                print("Fingers:", finger_count)
                arduino.write(str(finger_count).encode("ascii"))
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

            cv2.imshow("Finger Counter → Arduino", frame)
            if cv2.waitKey(1) & 0xFF == 27:
                break
    finally:
        cap.release()
        arduino.close()
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
