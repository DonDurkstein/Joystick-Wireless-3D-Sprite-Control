#include <Wire.h>
#include <MPU6050.h>
#include <SoftwareSerial.h>

MPU6050 motionSensor;
SoftwareSerial btModule(10, 11);  // RX, TX pins for Bluetooth

void setup() {
  Serial.begin(9600);
  btModule.begin(9600);
  Wire.begin();
  motionSensor.initialize();

  if (!motionSensor.testConnection()) {
    Serial.println("Error: MPU6050 not detected!");
    while (true); // stop execution
  } else {
    Serial.println("MPU6050 ready. Sending data...");
  }
}

void loop() {
  int16_t accelX, accelY, accelZ;
  int16_t gyroX, gyroY, gyroZ;

  // Read accelerometer and gyroscope values
  motionSensor.getMotion6(&accelX, &accelY, &accelZ, &gyroX, &gyroY, &gyroZ);

  // Send formatted data via Bluetooth (semicolon-separated for clarity)
  btModule.print(accelX); btModule.print(";");
  btModule.print(accelY); btModule.print(";");
  btModule.print(accelZ); btModule.print(";");
  btModule.print(gyroX); btModule.print(";");
  btModule.print(gyroY); btModule.print(";");
  btModule.println(gyroZ);

  delay(25); // Adjust update frequency
}
