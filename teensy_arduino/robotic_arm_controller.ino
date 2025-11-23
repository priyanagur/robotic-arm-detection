/*
 * Teensy 4.1 Arduino Code for Robotic Arm Control
 * Compatible with Python Robotic Arm Detection System
 * 
 * This code receives JSON commands via serial and controls the robotic arm
 */

#include <ArduinoJson.h>
#include <Servo.h>

// Servo objects for 6-DOF arm
Servo servo1;  // Base rotation
Servo servo2;  // Shoulder
Servo servo3;  // Elbow
Servo servo4;  // Wrist rotation
Servo servo5;  // Wrist bend
Servo servo6;  // Gripper

// Servo pins
const int SERVO_PINS[] = {2, 3, 4, 5, 6, 7};

// Current joint angles
float currentAngles[6] = {90, 90, 90, 90, 90, 90};

// Home position
const float homePosition[6] = {90, 90, 90, 90, 90, 90};

// Joint limits (degrees)
const float jointLimits[6][2] = {
  {0, 180},    // Base
  {0, 180},    // Shoulder
  {0, 180},    // Elbow
  {0, 180},    // Wrist rotation
  {0, 180},    // Wrist bend
  {0, 180}     // Gripper
};

bool emergencyStop = false;

void setup() {
  Serial.begin(115200);
  
  // Attach servos
  servo1.attach(SERVO_PINS[0]);
  servo2.attach(SERVO_PINS[1]);
  servo3.attach(SERVO_PINS[2]);
  servo4.attach(SERVO_PINS[3]);
  servo5.attach(SERVO_PINS[4]);
  servo6.attach(SERVO_PINS[5]);
  
  // Move to home position
  moveToHome();
  
  Serial.println("{\"status\": \"ready\"}");
}

void loop() {
  if (Serial.available()) {
    // Read JSON command
    StaticJsonDocument<512> doc;
    DeserializationError error = deserializeJson(doc, Serial);
    
    if (error) {
      Serial.print("{\"error\": \"JSON parse failed: ");
      Serial.print(error.c_str());
      Serial.println("\"}");
      return;
    }
    
    // Process command
    const char* cmdType = doc["type"];
    
    if (strcmp(cmdType, "position") == 0) {
      handlePositionCommand(doc);
    }
    else if (strcmp(cmdType, "joints") == 0) {
      handleJointCommand(doc);
    }
    else if (strcmp(cmdType, "gripper") == 0) {
      handleGripperCommand(doc);
    }
    else if (strcmp(cmdType, "home") == 0) {
      moveToHome();
      Serial.println("{\"status\": \"homed\"}");
    }
    else if (strcmp(cmdType, "stop") == 0) {
      emergencyStop = true;
      Serial.println("{\"status\": \"emergency_stop\"}");
    }
    else {
      Serial.println("{\"error\": \"unknown command\"}");
    }
  }
}

void handlePositionCommand(JsonDocument& doc) {
  if (emergencyStop) return;
  
  float x = doc["x"];
  float y = doc["y"];
  float z = doc["z"];
  int gripper = doc["gripper"] | 0;
  
  // TODO: Implement inverse kinematics here
  // This is a placeholder - you need to add your IK algorithm
  float angles[6];
  if (inverseKinematics(x, y, z, angles)) {
    moveToAngles(angles);
    setGripper(gripper);
    
    Serial.print("{\"status\": \"moved\", \"x\": ");
    Serial.print(x);
    Serial.print(", \"y\": ");
    Serial.print(y);
    Serial.print(", \"z\": ");
    Serial.print(z);
    Serial.println("}");
  } else {
    Serial.println("{\"error\": \"position unreachable\"}");
  }
}

void handleJointCommand(JsonDocument& doc) {
  if (emergencyStop) return;
  
  JsonArray anglesArray = doc["angles"];
  float angles[6];
  
  for (int i = 0; i < 6; i++) {
    angles[i] = anglesArray[i];
    
    // Clamp to limits
    if (angles[i] < jointLimits[i][0]) angles[i] = jointLimits[i][0];
    if (angles[i] > jointLimits[i][1]) angles[i] = jointLimits[i][1];
  }
  
  moveToAngles(angles);
  Serial.println("{\"status\": \"joints_moved\"}");
}

void handleGripperCommand(JsonDocument& doc) {
  if (emergencyStop) return;
  
  int state = doc["state"];
  setGripper(state);
  
  Serial.print("{\"status\": \"gripper_");
  Serial.print(state ? "closed" : "opened");
  Serial.println("\"}");
}

void moveToAngles(float angles[6]) {
  // Smooth movement
  const int steps = 50;
  const int delayMs = 10;
  
  for (int step = 0; step <= steps; step++) {
    float t = (float)step / steps;
    
    servo1.write(lerp(currentAngles[0], angles[0], t));
    servo2.write(lerp(currentAngles[1], angles[1], t));
    servo3.write(lerp(currentAngles[2], angles[2], t));
    servo4.write(lerp(currentAngles[3], angles[3], t));
    servo5.write(lerp(currentAngles[4], angles[4], t));
    servo6.write(lerp(currentAngles[5], angles[5], t));
    
    delay(delayMs);
  }
  
  // Update current angles
  for (int i = 0; i < 6; i++) {
    currentAngles[i] = angles[i];
  }
}

void setGripper(int state) {
  // 0 = open (0 degrees), 1 = close (180 degrees)
  int angle = state ? 180 : 0;
  servo6.write(angle);
  currentAngles[5] = angle;
}

void moveToHome() {
  float angles[6];
  for (int i = 0; i < 6; i++) {
    angles[i] = homePosition[i];
  }
  moveToAngles(angles);
  emergencyStop = false;
}

float lerp(float a, float b, float t) {
  return a + (b - a) * t;
}

// Placeholder inverse kinematics - IMPLEMENT YOUR OWN
bool inverseKinematics(float x, float y, float z, float angles[6]) {
  // This is a PLACEHOLDER
  // You need to implement proper IK based on your robot's configuration
  
  // For now, just return a simple approximation
  angles[0] = atan2(y, x) * 180.0 / PI;  // Base rotation
  
  float r = sqrt(x*x + y*y);
  float d = sqrt(r*r + z*z);
  
  // Simple 2-link IK for shoulder and elbow
  float L1 = 150.0;  // Shoulder link length (mm)
  float L2 = 120.0;  // Elbow link length (mm)
  
  if (d > (L1 + L2)) return false;  // Unreachable
  
  float cosElbow = (L1*L1 + L2*L2 - d*d) / (2*L1*L2);
  angles[2] = acos(cosElbow) * 180.0 / PI;
  
  float alpha = atan2(z, r);
  float beta = asin(L2 * sin(angles[2] * PI / 180.0) / d);
  angles[1] = (alpha + beta) * 180.0 / PI;
  
  angles[3] = 90;  // Wrist rotation
  angles[4] = 90;  // Wrist bend
  angles[5] = currentAngles[5];  // Keep current gripper state
  
  return true;
}
