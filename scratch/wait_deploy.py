import os
import requests
import time
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}
srv_id = 'srv-d7iv249o3t8c73b21870'
deploy_id = 'dep-d80mted7vvec73ebi7k0'

while True:
    res = requests.get(f'https://api.render.com/v1/services/{srv_id}/deploys/{deploy_id}', headers=headers)
    if res.status_code == 200:
        status = res.json()['status']
        print(f"Status: {status}")
        if status in ['live', 'build_failed', 'update_failed', 'canceled', 'deactivated']:
            break
    else:
        print(f"Error: {res.status_code}")
    time.sleep(15)
