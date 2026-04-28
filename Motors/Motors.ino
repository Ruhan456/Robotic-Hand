#include <Wire.h>
#include <Adafruit_PWMServoDriver.h>

Adafruit_PWMServoDriver pwm = Adafruit_PWMServoDriver(0x40);

#define SERVO_MIN 150
#define SERVO_MAX 600

// Updated to match your 6-channel test code
int servoChannels[] = {0, 1, 2, 13, 14, 15}; 
int numServos = 6;
String inputBuffer = "";

int degreeToPulse(int deg) {
  return map(deg, 0, 180, SERVO_MIN, SERVO_MAX);
}

void setServo(uint8_t ch, int deg) {
  pwm.setPWM(ch, 0, degreeToPulse(deg));
}

void processLine(String line) {
  line.trim(); // Remove any hidden \r or spaces
  Serial.print("Raw Received: ["); 
  Serial.print(line);
  Serial.println("]");

  int f[6]; 
  // Attempt to parse 5 or 6 values
  int parsed = sscanf(line.c_str(), "%d,%d,%d,%d,%d,%d", &f[0], &f[1], &f[2], &f[3], &f[4], &f[5]);

  if (parsed >= 5) {
    Serial.print("Success! Parsed "); Serial.print(parsed); Serial.println(" fingers.");
    for (int i = 0; i < parsed; i++) {
      int angle = (f[i] == 1) ? 180 : 0;
      setServo(servoChannels[i], angle);
    }
  } else {
    Serial.println("Error: Parsing failed. Check Python format.");
  }
}

void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  pwm.begin();
  pwm.setOscillatorFrequency(27000000);
  pwm.setPWMFreq(50);
  delay(500);

  // Center servos like the test code did
  for (int i = 0; i < numServos; i++) {
    setServo(servoChannels[i], 90);
  }
  Serial.println("READY - Waiting for Python data...");
}

void loop() {
  while (Serial.available()) {
    char c = Serial.read();
    if (c == '\n') {
      processLine(inputBuffer);
      inputBuffer = "";
    } else if (c != '\r') {
      inputBuffer += c;
    }
  }
}