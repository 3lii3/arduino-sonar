#include <Arduino.h>
#include <Stepper.h>
#include <NewPing.h>

const int stepsPerRevolution = 2048;
// this controls how many steps the stepper motor will move.
// more = could skip some degrees, less = may be slow
const int stepsIncrement = 5;

// ultra Sonic sensor PINs
const int TRIG_PIN = 2;
const int ECHO_PIN = 6;
const int MAX_DISTANCE = 100;

// Stepper motor PINs
const int stepper_IN1 = 8;
const int stepper_IN2 = 9;
const int stepper_IN3 = 10;
const int stepper_IN4 = 11;

// button pin
const int BUTTON_PIN = 4;

NewPing Sensor(TRIG_PIN, ECHO_PIN, MAX_DISTANCE);

unsigned int distance = 0;
unsigned int current_step = 0;

int direction = 1;

// Pin order: IN1, IN3, IN2, IN4
// Do not change order here
Stepper stepper(stepsPerRevolution, stepper_IN1, stepper_IN3, stepper_IN2, stepper_IN4);

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Serial.begin(9600);
  stepper.setSpeed(10);
}

void loop() {
  // stops at 360 degrees.
  if (current_step >= stepsPerRevolution) {
    direction = -1;
  } else if (current_step <= 0) {
    direction = 1;
  }

  // changes direction when a button is pressed
  if (digitalRead(BUTTON_PIN) == LOW) {
    direction = direction * -1;
  }

  current_step += stepsIncrement * direction;
  stepper.step(direction * stepsIncrement);

  // sends 5 signals instead of one, and check the median,
  // used to filter out noise and clear the output.
  distance = Sensor.convert_cm(Sensor.ping_median(5));

  if (distance == 0) distance = MAX_DISTANCE;
  
  // Formats the message before sending to the serial.
  String str = String(current_step) + ":" + stepsPerRevolution + ":" + distance + ":" + MAX_DISTANCE + ";";
  Serial.println(str);
}