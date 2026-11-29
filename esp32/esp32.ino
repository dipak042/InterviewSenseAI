ESP8266 FIRMWARE CODE: 
#include <Arduino.h>

#define GREEN_LED D1
#define RED_LED D2

String command = "OFF";
String input = "";

unsigned long previousBlink = 0;
bool redState = false;

void allOff() {
    digitalWrite(GREEN_LED, LOW);
    digitalWrite(RED_LED, LOW);
}

void setup() {
    Serial.begin(9600);

    pinMode(GREEN_LED, OUTPUT);
    pinMode(RED_LED, OUTPUT);

    allOff();

    Serial.println("INTERVIEWSENSE_READY");
}

void loop() {

    while (Serial.available()) {
        char c = Serial.read();

        if (c == '\n') {
            input.trim();
            command = input;
            input = "";

            if (command == "GOOD") {
                allOff();
                digitalWrite(GREEN_LED, HIGH);
            }
            else if (command == "AWAY") {
                allOff();
                digitalWrite(RED_LED, HIGH);
            }
            else if (command == "NO_FACE") {
                allOff();
                redState = false;
                previousBlink = millis();
            }
            else if (command == "OFF") {
                allOff();
            }
        }
        else if (c != '\r') {
            input += c;
        }
    }

    if (command == "NO_FACE") {
        if (millis() - previousBlink >= 300) {
            previousBlink = millis();
            redState = !redState;
            digitalWrite(RED_LED, redState);
        }
    }
}