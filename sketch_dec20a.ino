#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
#include <Wire.h>
#include <U8g2lib.h>

// ====================
// TOUCH CONFIG
// ====================
#define TOUCH_PIN 27
#define TOUCH_THRESHOLD 100

bool alreadyTouched = false;

// ====================
// WIFI & SERVER
// ====================
const char* ssid = "Wireless_Expo";
const char* password = "";
const char* serverURL = "http://192.168.100.13:8000/generate";

// ====================
// OLED (rotated)
// ====================
U8G2_SH1106_128X64_NONAME_F_HW_I2C u8g2(U8G2_R2, U8X8_PIN_NONE);

// ====================
// FACE ANIMATION
// ====================
bool eyesOpen = true;
unsigned long lastBlink = 0;
const unsigned long blinkInterval = 4000;

// ====================
// DISPLAY MODE
// ====================
enum DisplayMode { FACE, TEXT };
DisplayMode currentMode = FACE;
unsigned long textStartTime = 0;
const unsigned long textDuration = 3000;

// ====================
// DRAW FACE
// ====================
void drawFace(bool open) {
  u8g2.clearBuffer();

  if (open) {
    u8g2.drawDisc(42, 26, 8);
    u8g2.drawDisc(86, 26, 8);
    u8g2.setDrawColor(0);
    u8g2.drawDisc(42, 26, 3);
    u8g2.drawDisc(86, 26, 3);
    u8g2.setDrawColor(1);
  } else {
    u8g2.drawLine(34, 26, 50, 26);
    u8g2.drawLine(78, 26, 94, 26);
  }

  for (int i = 0; i <= 20; i++) {
    int x = 54 + i;
    int y = 46 + (int)(2 * sin(i * 3.14159 / 20.0));
    u8g2.drawPixel(x, y);
  }

  u8g2.sendBuffer();
}

// ====================
// DISPLAY TEXT LINES
// ====================
void displayLines(JsonArray lines) {
  u8g2.clearBuffer();
  u8g2.setFont(u8g2_font_6x10_tf);

  int y = 12;
  for (JsonVariant line : lines) {
    u8g2.drawStr(0, y, line.as<const char*>());
    y += 10;
  }

  u8g2.sendBuffer();
}

// ====================
// FETCH SERVER TEXT
// ====================
void fetchAndDisplaySentence() {
  if (WiFi.status() != WL_CONNECTED) return;

  HTTPClient http;
  http.begin(serverURL);

  int httpCode = http.GET();
  if (httpCode == 200) {
    StaticJsonDocument<1024> doc;
    if (!deserializeJson(doc, http.getString())) {
      JsonArray lines = doc["lines"].as<JsonArray>();
      displayLines(lines);
      currentMode = TEXT;
      textStartTime = millis();
    }
  }
  http.end();
}

// ====================
// SETUP
// ====================
void setup() {
  Serial.begin(115200);

  u8g2.begin();
  drawFace(true);

  WiFi.begin(ssid, password);
  while (WiFi.status() != WL_CONNECTED) delay(300);

  Serial.println("WiFi OK");
}

// ====================
// LOOP
// ====================
void loop() {
  int touchValue = touchRead(TOUCH_PIN);
  Serial.println(touchValue);

  // TOUCH DETECTION
  if (touchValue < TOUCH_THRESHOLD && !alreadyTouched) {
    alreadyTouched = true;
    fetchAndDisplaySentence();
  }

  if (touchValue > TOUCH_THRESHOLD + 10) {
    alreadyTouched = false;
  }

  // RETURN TO FACE
  if (currentMode == TEXT && millis() - textStartTime > textDuration) {
    currentMode = FACE;
    drawFace(eyesOpen);
  }

  // FACE ANIMATION
  if (currentMode == FACE) {
    if (millis() - lastBlink > blinkInterval) {
      eyesOpen = !eyesOpen;
      drawFace(eyesOpen);
      lastBlink = millis();
    }
  }

  delay(80);
}
