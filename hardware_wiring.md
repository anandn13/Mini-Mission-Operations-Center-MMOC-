# Hardware Wiring (ESP32 + BME280)

- BME280 VCC -> 3.3V
- BME280 GND -> GND
- BME280 SDA -> GPIO21
- BME280 SCL -> GPIO22

If using INA219, connect to same I2C bus. For GPS, wire TX->RX2, RX->TX2 (GPIO16/17). Ensure common ground.
