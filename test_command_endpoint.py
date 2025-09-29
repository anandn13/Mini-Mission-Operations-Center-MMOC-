# test_command_endpoint.py
import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

def test_health():
    r = client.get('/health')
    assert r.status_code == 200
    assert r.json()['status'] == 'ok'

def test_send_command():
    payload = {'node_id':'testnode','cmd':'ping','params':{}}
    r = client.post('/command', json=payload)
    assert r.status_code == 200
    assert 'topic' in r.json()

