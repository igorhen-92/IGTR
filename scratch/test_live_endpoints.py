import os
import requests
from dotenv import load_dotenv

load_dotenv()
sync_key = os.getenv('SYNC_API_KEY', 'igtr_sync_cron_v1')

print("--- TEST 1: GET /api/v1/health/market_data ---")
url_health = 'https://igtr-sovereign-dash.onrender.com/api/v1/health/market_data'
res_health = requests.get(url_health)
print(f"Status: {res_health.status_code}")
print(f"Body: {res_health.text}")

print("\n--- TEST 2: POST /api/v1/sync/market_data (NO TOKEN) ---")
url_sync = 'https://igtr-sovereign-dash.onrender.com/api/v1/sync/market_data'
res_sync_no_token = requests.post(url_sync)
print(f"Status: {res_sync_no_token.status_code}")
print(f"Body: {res_sync_no_token.text}")

print("\n--- TEST 3: POST /api/v1/sync/market_data (WITH TOKEN) ---")
headers = {'Authorization': f'Bearer {sync_key}', 'Accept': 'application/json'}
res_sync_token = requests.post(url_sync, headers=headers)
print(f"Status: {res_sync_token.status_code}")
print(f"Body: {res_sync_token.text}")
