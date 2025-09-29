# 🚀 Mini Mission Operations Center (MMOC)

A complete end-to-end project that replicates a miniature spacecraft operations center.

**Features:**
- Real-time telemetry (battery voltage, temperature, position, status).
- Command uplink (toggle payload, reset, change mode) with acknowledgements.
- Backend (FastAPI) that subscribes to MQTT, stores telemetry to PostgreSQL, and forwards updates via WebSockets.
- Frontend (React + Vite + Tailwind) with map, charts, logs, and command console.
- Telemetry simulator (Python) and ESP32 example firmware for hardware integration.
- Docker-compose orchestration with Postgres and Mosquitto MQTT.

---

## Table of Contents
1. Quickstart
2. Architecture
3. Repo layout
4. Hardware
5. Installation — Local & Docker
6. Running the system
7. Frontend usage
8. Troubleshooting
9. Tests & CI
10. License & Contact

---

## 1) Quickstart (Docker — recommended)
1. Clone repo:
```bash
git clone <your-repo-url> mmoc && cd mmoc/infra
```

2. Build and start everything:

```bash
docker-compose up --build
```

3. Start a simulator (on host):

```bash
python3 ../simulator/telemetry_sim.py --node-id sim1 --broker localhost --port 1883
```

4. Open the frontend in your browser: `http://localhost:5173`
5. Send a command from the UI and see the simulator react.

---

## 2) Architecture

* Nodes (ESP32 / simulator) → publish telemetry to MQTT (topic `mmoc/telemetry/{node}`).
* Backend subscribes to telemetry topics, stores messages to Postgres, and pushes messages to connected WebSocket clients.
* Frontend connects to backend WebSocket for real-time updates and calls REST `/command` endpoint to send commands.

---

## 3) Repo layout

(See repository file tree in project root)

---

## 4) Hardware (ESP32 example)

Parts:

* ESP32 DevKit v1
* BME280 (temperature/pressure/humidity)
* INA219 (optional for voltage/current)
* GPS module (optional)

Wiring summary (I2C):

* BME280 SDA -> GPIO21, SCL -> GPIO22, VCC -> 3.3V, GND -> GND

Full wiring diagrams: `docs/hardware_wiring.md`.

---

## 5) Installation — Local & Docker

### Prereqs (host):

* Docker & docker-compose
* Python 3.10+ (for simulator & tests)
* Node.js 18+ (optional if you want to run frontend locally)

### Environment

Copy backend `.env.example` to `backend/.env` and modify secrets if desired.

### Docker (recommended)

From `infra/`:

```bash
docker-compose up --build
```

This brings up: Postgres, Mosquitto, Backend, Frontend. The backend connects to Mosquitto and Postgres; frontend served by Vite.

---

## 6) Running the system

1. Start containers (see Quickstart).
2. Start the simulator on the host (or flash ESP32 firmware and set MQTT broker IP):

```bash
python3 simulator/telemetry_sim.py --node-id sim1 --broker localhost
```

3. Open UI at `http://localhost:5173` and watch live telemetry.

---

## 7) Frontend usage

* Map: shows latest position points.
* Charts: live chart of battery and temperature (with replay).
* Command Console: send commands and watch acknowledgements.

---

## 8) Troubleshooting

See `docs/troubleshooting.md` for a checklist. Common issues:

* No telemetry in UI: ensure simulator or device publishes to `mmoc/telemetry/<node>` and backend connected to MQTT.
* Backend 500: check `DATABASE_URL` and db container logs.
* ESP32 won't connect to MQTT: verify network and broker IP.

---

## 9) Tests & CI

* Basic pytest tests included for backend command API.
* GitHub Actions workflow included: runs tests, lints, and builds docker images.

---

## 10) License & Contact

Licensed under the MIT License. See `LICENSE`.

**Contact:** T Anandha Bagavathi — [anandhabagavathileos@gmail.com](mailto:anandhabagavathileos@gmail.com)

Have fun! 🚀

---

## Performance notes

- Backend decouples MQTT IO from DB and WebSocket broadcasting via an async queue to prevent cross-thread blocking.
- SQLAlchemy engine uses tuned pooling (`pool_size`, `max_overflow`, `pool_pre_ping`) to reduce connect latency under burst loads.
- Frontend throttles telemetry UI updates using `requestAnimationFrame` batching to minimize re-render overhead.
- Mosquitto tuned with `autosave_interval`, `max_inflight_messages`, and `max_queued_messages` to handle bursts smoothly.


