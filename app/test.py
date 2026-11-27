import json
from fastapi.testclient import TestClient
from app.main import app
c = TestClient(app, raise_server_exceptions=True)
r = c.post("/webhook", json=json.load(open("payloads/payload_suspicious.json")))
print(r.status_code)
print(json.dumps(r.json(), ensure_ascii=False, indent=2))