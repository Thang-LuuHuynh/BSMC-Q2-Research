/*
 * Sanitized ESP32 Wi-Fi Bridge Template (NO embedded credentials).
 *
 * Original `info/huhu/huhu/esp32_wifi_bridge/esp32_wifi_bridge.ino` is excluded
 * from Git via `.gitignore` and preserved locally on the Windows machine only.
 *
 * Before compiling/flashing (only with explicit user approval), copy this file
 * to a local untracked sketch or define secrets in an untracked `wifi_secrets.h`.
 */

#ifndef WIFI_SECRETS_H
#define WIFI_SSID     "YOUR_WIFI_SSID"
#define WIFI_PASSWORD "YOUR_WIFI_PASSWORD"
#endif

// Example usage in sketch:
// #include <WiFi.h>
// #include "wifi_secrets.h"
// void setup() {
//   WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
// }
