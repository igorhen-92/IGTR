import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}

services = {
    'IGTR': 'crn-d7iorptckfvc73faldug',
    'igtr-worker': 'srv-d7ffr9d8nd3s73dsf2eg',
    'igtr-sovereign-dash': 'srv-d7er19favr4c73d53910'
}

for name, sid in services.items():
    print(f"\n--- ENV for {name} ({sid}) ---")
    res = requests.get(f'https://api.render.com/v1/services/{sid}/env-vars', headers=headers)
    if res.status_code == 200:
        for item in res.json():
            ev = item.get('envVar', {})
            val = ev.get('value', '')
            if len(val) > 10: val = val[:10] + '...'
            print(f"{ev.get('key')}: {val}")
    else:
        print('Failed:', res.status_code)
