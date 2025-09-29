# Troubleshooting

1. No telemetry in UI
  - Is the simulator running? (see simulator/telemetry_sim.py)
  - Is Mosquitto running on port 1883? `docker ps`.
  - Check backend logs: `docker-compose logs backend`.

2. Backend startup errors
  - Check DB connection string in backend/.env
  - Ensure Postgres is healthy: `docker-compose logs db`

3. ESP32 MQTT issues
  - Verify broker IP is reachable from the ESP32 network.
  - Check credentials and network connectivity.
