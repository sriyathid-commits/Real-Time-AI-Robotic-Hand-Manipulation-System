#include <Servo.h>

Servo thumb;
Servo fingers;
Servo rotation;
Servo bending;

void setup() {
  Serial.begin(9600);

  thumb.attach(3);
  fingers.attach(5);
  rotation.attach(6);
  bending.attach(9);

  thumb.write(90);
  fingers.write(90);
  rotation.write(90);
  bending.write(90);
}

void loop() {

  if (Serial.available()) {

    String data = Serial.readStringUntil('\n');
    data.trim();

    int t = data.indexOf("T:");
    int f = data.indexOf("F:");
    int r = data.indexOf("R:");
    int b = data.indexOf("B:");

    if (t != -1 && f != -1 && r != -1 && b != -1) {

      int thumbVal =
          constrain(data.substring(t + 2, f).toInt(), 0, 180);

      int fingerVal =
          constrain(data.substring(f + 2, r).toInt(), 0, 180);

      int rotVal =
          constrain(data.substring(r + 2, b).toInt(), 0, 180);

      int bendVal =
          constrain(data.substring(b + 2).toInt(), 0, 180);

      thumb.write(thumbVal);
      fingers.write(fingerVal);
      rotation.write(rotVal);
      bending.write(bendVal);
    }
  }
}