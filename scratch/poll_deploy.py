import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {
    'Authorization': f'Bearer {api_key}', 
    'Accept': 'application/json'
}

web_id = 'srv-d7er19favr4c73d53910'

print("Polling deploy status for Web Service...")
for _ in range(40):
    res = requests.get(f'https://api.render.com/v1/services/{web_id}/deploys', headers=headers)
    if res.status_code == 200:
        deploys = res.json()
        if deploys:
            latest = deploys[0]['deploy']
            status = latest['status']
            print(f"Deploy ID: {latest['id']}, Status: {status}")
            if status in ['live', 'build_failed', 'update_failed', 'canceled', 'deactivated']:
                break
    time.sleep(5)
