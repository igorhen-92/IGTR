import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}
res = requests.get('https://api.render.com/v1/services', headers=headers)

if res.status_code == 200:
    for item in res.json():
        srv = item.get('service', {})
        print(f"Service: {srv.get('name')}")
        print(f"  ID: {srv.get('id')}")
        print(f"  Type: {srv.get('type')}")
        print(f"  URL: {srv.get('serviceDetails', {}).get('url', 'N/A')}")
else:
    print('Failed to get services:', res.status_code, res.text)
