import os
import time
import requests
from dotenv import load_dotenv

load_dotenv('C:/Projetos/IGTR/.env')
render_api_key = os.getenv('RENDER_API_KEY')

headers = {
    'Authorization': f'Bearer {render_api_key}',
    'Accept': 'application/json'
}

service_ids = ['srv-d7er1935rvpwcc7082a0', 'srv-d7er19favr4c73d53910'] # From previous run
# Let's dynamically find them instead of hardcoding
resp = requests.get('https://api.render.com/v1/services', headers=headers)
services = [s['service'] for s in resp.json() if 'igtr' in s['service']['name'].lower()]

print(f"Waiting for {len(services)} services to become LIVE...")

max_wait = 300 # 5 minutes
start = time.time()

while time.time() - start < max_wait:
    all_live = True
    for svc in services:
        srv_id = svc['id']
        name = svc['name']
        deploys_resp = requests.get(f'https://api.render.com/v1/services/{srv_id}/deploys?limit=1', headers=headers)
        if deploys_resp.status_code == 200:
            deploys = deploys_resp.json()
            if deploys:
                deploy = deploys[0]['deploy']
                status = deploy['status']
                print(f"Service {name}: {status}")
                if status != 'live':
                    all_live = False
    
    if all_live:
        print("All services are LIVE!")
        # Print URLs
        for svc in services:
            print(f"URL for {svc['name']}: {svc.get('url', 'Not found in API')}")
        break
    
    time.sleep(15)

if not all_live:
    print("Timeout waiting for services to become LIVE.")
