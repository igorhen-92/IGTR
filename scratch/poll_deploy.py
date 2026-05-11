import os
import requests
import time
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}

# Get web service
res = requests.get('https://api.render.com/v1/services', headers=headers, params={'type': 'web_service'})
services = res.json()
if not services:
    print('No web service found')
    exit(1)

srv_id = services[0]['service']['id']
print(f'Monitoring service {srv_id}')

while True:
    res = requests.get(f'https://api.render.com/v1/services/{srv_id}/deploys', headers=headers)
    deploys = res.json()
    latest = deploys[0]['deploy']
    status = latest['status']
    print(f"Deploy {latest['id']} status: {status}")
    if status in ['live', 'build_failed', 'update_failed', 'canceled']:
        break
    time.sleep(10)
