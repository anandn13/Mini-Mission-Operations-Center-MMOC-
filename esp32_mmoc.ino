#include <WiFi.h>
#include <PubSubClient.h>
#include <Wire.h>
#include <Adafruit_Sensor.h>
#include <Adafruit_BME280.h>

const char* ssid = "YOUR_SSID";
const char* pass = "YOUR_PASS";
const char* mqtt_server = "192.168.1.100"; // replace with broker IP

WiFiClient espClient;
PubSubClient client(espClient);
Adafruit_BME280 bme;

void callback(char* topic, byte* payload, unsigned int length) {
  // handle incoming commands/acks if desired
}

void reconnect() {
  while (!client.connected()) {
    if (client.connect("esp32_mmoc")) {
      client.subscribe("mmoc/command/esp32-01");
    } else {
      delay(2000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  WiFi.begin(ssid, pass);
  while (WiFi.status() != WL_CONNECTED) { delay(500); Serial.print('.'); }
  client.setServer(mqtt_server, 1883);
  client.setCallback(callback);
  if (!bme.begin(0x76)) { Serial.println("BME280 not found"); }
}

void loop() {
  if (!client.connected()) reconnect();
  client.loop();

  float temp = bme.readTemperature();
  float v = 3.7; // replace with ADC measurement
  String payload = "{";
  payload += "\"node_id\":\"esp32-01\",";
  payload += "\"battery_v\":" + String(v) + ",";
  payload += "\"temp_c\":" + String(temp) + ",";
  payload += "\"seq\":" + String(millis());
  payload += "}";
  client.publish("mmoc/telemetry/esp32-01", payload.c_str());
  delay(2000);
}

