#!/usr/bin/env python3
import time
import json
import argparse
import random
import paho.mqtt.client as mqtt

parser = argparse.ArgumentParser()
parser.add_argument('--node-id', default='sim1')
parser.add_argument('--broker', default='localhost')
parser.add_argument('--port', type=int, default=1883)
args = parser.parse_args()

client = mqtt.Client()
client.connect(args.broker, args.port, 60)

def make_payload(node_id):
    return {
        'node_id': node_id,
        'battery_v': round(3.3 + random.random()*1.6, 2),
        'temp_c': round(15 + random.random()*20, 2),
        'lat': 12.9716 + (random.random()-0.5)*0.02,
        'lon': 77.5946 + (random.random()-0.5)*0.02,
        'mode': random.choice(['nominal','safe','payload']),
        'seq': int(time.time())
    }

print('Starting telemetry simulator -> mqtt://%s:%s' % (args.broker, args.port))
while True:
    p = make_payload(args.node_id)
    client.publish(f'mmoc/telemetry/{args.node_id}', json.dumps(p))
    print('published', p)
    time.sleep(2)

