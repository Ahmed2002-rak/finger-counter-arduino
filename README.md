# Finger Counter → Arduino LED Control

This project uses a webcam + MediaPipe hand tracking to count raised fingers, and (optionally) sends the count to an Arduino over Serial to light up LEDs.

## What’s inside
- `app/finger_count.py` — single-hand finger counter (on-screen + console)
- `app/finger_count_multi.py` — multi-hand finger counter (per-hand + total)
- `app/finger_count_to_arduino.py` — sends the finger count to Arduino over Serial
- `arduino/arduino_leds_ctrl.ino` — Arduino sketch that lights up 0–5 LEDs based on the received digit
- `requirements.txt` — Python dependencies

---

## Requirements

### Known working Python version
⚠️ I previously had issues with newer Python (e.g., 3.13).  
✅ **Use Python 3.11** (recommended / known working).

### Hardware
- Arduino Uno/Nano (or compatible)
- 5x LEDs
- 5x resistors (220Ω recommended)
- Breadboard + jumper wires

---

## Setup (Windows)

### 1) Create a virtual environment

If Python 3.11 is installed:
```powershell
py -3.11 -m venv venv
```

If you only have `python` on PATH (and it points to 3.11):
```powershell
python -m venv venv
```

### 2) Activate the venv

PowerShell:
```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks scripts:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

CMD:
```bat
venv\Scripts\activate
```

### 3) Install dependencies
```powershell
pip install -r requirements.txt
```

---

## Run (camera-only)

Single hand:
```powershell
python app\finger_count.py
```

Multi-hand:
```powershell
python app\finger_count_multi.py
```

Optional camera selection (if you have multiple cameras):
```powershell
python app\finger_count.py --camera 1
```

Press **ESC** to exit.

---

## Arduino Mode (Finger count → LEDs)

### Wiring (5 LEDs)
The Arduino sketch uses digital pins **4, 5, 6, 7, 8**.

For each LED:
- Arduino pin (4..8) → **220Ω resistor** → LED **anode (+)**
- LED **cathode (-)** → **GND**

You can share the same GND rail for all LEDs.

### Upload Arduino code
1. Open `arduino/arduino_leds_ctrl.ino` in Arduino IDE
2. Select your board + COM port
3. Upload

### Run Arduino mode

Example (Windows / COM11):
```powershell
python app\finger_count_to_arduino.py --port COM11 --baud 9600
```

If you don’t know the port:
- Windows: Device Manager → Ports (COM & LPT)
- Arduino IDE: Tools → Port

Notes:
- Close **Arduino Serial Monitor** before running Python (it can lock the port).
- Baud rate must match the Arduino sketch (default **9600**).

---

## Troubleshooting

- **Camera doesn’t open**: try `--camera 1` (or another index).
- **Arduino not responding**:
  - Confirm correct `--port` (COMxx)
  - Ensure Arduino code is uploaded
  - Ensure baud rate is 9600 on both sides
  - Close Serial Monitor before running Python
