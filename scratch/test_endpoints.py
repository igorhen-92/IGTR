import sys
import traceback
import os
os.environ['SYNC_API_KEY'] = 'test-key-123'

from src.dashboard.app import app
from fastapi.testclient import TestClient

client = TestClient(app)

try:
    print('Testing GET /api/v1/health/market_data...')
    res1 = client.get('/api/v1/health/market_data')
    print('Status:', res1.status_code)
    print('Response:', res1.json())
    
    print('\nTesting POST /api/v1/sync/market_data (No token)...')
    res2 = client.post('/api/v1/sync/market_data')
    print('Status:', res2.status_code)
    
    print('\nTesting POST /api/v1/sync/market_data (Valid token)...')
    res3 = client.post('/api/v1/sync/market_data', headers={'Authorization': 'Bearer test-key-123'})
    print('Status:', res3.status_code)
except Exception as e:
    traceback.print_exc()
    sys.exit(1)
