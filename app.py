# app.py
import os
import json
import threading
import asyncio
from typing import Dict, Set
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from db import engine
from models import Telemetry
import paho.mqtt.client as mqtt
from sqlalchemy.orm import Session
from db import SessionLocal

# create tables if not exist
Telemetry.metadata.create_all(bind=engine)

MQTT_BROKER = os.getenv('MQTT_BROKER','mosquitto')
MQTT_PORT = int(os.getenv('MQTT_PORT','1883'))

app = FastAPI(title='MMOC Backend')
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'])

# Simple WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active: Dict[str, Set[WebSocket]] = {}
    async def connect(self, node_id: str, ws: WebSocket):
        await ws.accept()
        self.active.setdefault(node_id, set()).add(ws)
    def disconnect(self, node_id: str, ws: WebSocket):
        self.active.get(node_id, set()).discard(ws)
    async def send(self, node_id: str, message: dict):
        conns = list(self.active.get(node_id, []))
        for ws in conns:
            try:
                await ws.send_json(message)
            except Exception:
                self.disconnect(node_id, ws)

manager = ConnectionManager()

# Async queue to decouple MQTT thread from DB + WS work
event_queue: asyncio.Queue | None = None

# MQTT setup
mqtt_client = mqtt.Client()

# We'll capture the running loop at startup to use from MQTT thread
event_loop: asyncio.AbstractEventLoop | None = None


def mqtt_on_connect(client, userdata, flags, rc):
    print('Connected to MQTT broker, rc=', rc)
    client.subscribe('mmoc/telemetry/+')
    client.subscribe('mmoc/ack/+')


def mqtt_on_message(client, userdata, msg):
    # lightweight parsing only, enqueue for event loop processing
    global event_loop, event_queue
    try:
        topic = msg.topic
        payload = msg.payload.decode()
        if event_loop and event_loop.is_running() and event_queue is not None:
            asyncio.run_coroutine_threadsafe(event_queue.put((topic, payload)), event_loop)
    except Exception as e:
        print('Error handling MQTT message', e)

mqtt_client.on_connect = mqtt_on_connect
mqtt_client.on_message = mqtt_on_message

@app.on_event('startup')
async def startup():
    global event_loop, event_queue
    event_loop = asyncio.get_running_loop()
    event_queue = asyncio.Queue()

    async def consumer():
        while True:
            topic, payload = await event_queue.get()
            try:
                parts = topic.split('/')
                if len(parts) >= 3 and parts[1] == 'telemetry':
                    node_id = parts[2]
                    data = json.loads(payload)
                    db: Session = SessionLocal()
                    try:
                        t = Telemetry(node_id=node_id, payload=data)
                        db.add(t)
                        db.commit()
                    finally:
                        db.close()
                    await manager.send(node_id, {'type':'telemetry','data':data})
                elif len(parts) >= 3 and parts[1] == 'ack':
                    node_id = parts[2]
                    data = json.loads(payload)
                    await manager.send(node_id, {'type':'ack','data':data})
            except Exception as e:
                print('consumer error', e)
            finally:
                event_queue.task_done()

    # start consumer task
    asyncio.create_task(consumer())
    # run mqtt loop in background
    def run_mqtt():
        try:
            mqtt_client.connect(MQTT_BROKER, MQTT_PORT, 60)
            mqtt_client.loop_forever()
        except Exception as e:
            print('mqtt connect error', e)
    thread = threading.Thread(target=run_mqtt, daemon=True)
    thread.start()

# WebSocket endpoint
@app.websocket('/ws/{node_id}')
async def websocket_endpoint(websocket: WebSocket, node_id: str):
    await manager.connect(node_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(node_id, websocket)

# Command model
class Command(BaseModel):
    node_id: str
    cmd: str
    params: dict = {}

@app.post('/command')
def send_command(c: Command):
    topic = f'mmoc/command/{c.node_id}'
    payload = json.dumps({'cmd':c.cmd,'params':c.params})
    mqtt_client.publish(topic, payload)
    return {'status':'sent','topic':topic}

@app.get('/health')
def health():
    return {'status':'ok'}

