/*
  Arduino LED Controller (0–5 LEDs) via Serial

  - Listens on Serial @ 9600 baud
  - Expects a single ASCII digit: '0'..'5'
  - Lights up that many LEDs connected to pins 4,5,6,7,8

  Wiring (for each LED):
    Pin (4..8) -> 220Ω resistor -> LED anode (+)
    LED cathode (-) -> GND
*/

const int LED_PINS[] = {4, 5, 6, 7, 8};
const int NUM_LEDS = 5;

void setup() {
  Serial.begin(9600);

  // Initialize pins
  for (int i = 0; i < NUM_LEDS; i++) {
    pinMode(LED_PINS[i], OUTPUT);
    digitalWrite(LED_PINS[i], LOW);
  }

  // Quick startup animation (optional)
  for (int i = 0; i < NUM_LEDS; i++) {
    digitalWrite(LED_PINS[i], HIGH);
    delay(120);
    digitalWrite(LED_PINS[i], LOW);
  }
}

void loop() {
  if (!Serial.available()) return;

  const char c = Serial.read();     // read one character
  const int fingers = c - '0';      // convert '0'..'5' to int

  // Safety clamp (ignore unexpected values)
  int n = fingers;
  if (n < 0) n = 0;
  if (n > NUM_LEDS) n = NUM_LEDS;

  // Turn all LEDs off
  for (int i = 0; i < NUM_LEDS; i++) {
    digitalWrite(LED_PINS[i], LOW);
  }

  // Turn on LEDs according to finger count
  for (int i = 0; i < n; i++) {
    digitalWrite(LED_PINS[i], HIGH);
  }
}
