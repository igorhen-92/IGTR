import sys
import os
from dotenv import load_dotenv

load_dotenv()
from src.dashboard.app import app
from fastapi.testclient import TestClient

client = TestClient(app)

print('--- TEST 1: GET /api/v1/health/market_data ---')
res_health = client.get('/api/v1/health/market_data')
print('Status:', res_health.status_code)
print('Response:', res_health.json())

print('\n--- TEST 2: POST /api/v1/sync/market_data (NO TOKEN) ---')
res_sync_401 = client.post('/api/v1/sync/market_data')
print('Status:', res_sync_401.status_code)

print('\n--- TEST 3: POST /api/v1/sync/market_data (WITH TOKEN) ---')
token = os.environ.get('SYNC_API_KEY')
res_sync_200 = client.post('/api/v1/sync/market_data', headers={'Authorization': f'Bearer {token}'})
print('Status:', res_sync_200.status_code)
print('Response:', res_sync_200.json())
