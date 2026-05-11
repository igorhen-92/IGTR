import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {
    'Authorization': f'Bearer {api_key}', 
    'Accept': 'application/json',
    'Content-Type': 'application/json'
}

srv_id = 'srv-d7iv249o3t8c73b21870'
res = requests.post(f'https://api.render.com/v1/services/{srv_id}/deploys', headers=headers, json={"clearCache": "clear"})
if res.status_code in [200, 201]:
    deploy_id = res.json().get('id')
    print(f"Deploy triggered! ID: {deploy_id}")
else:
    print('Failed:', res.status_code, res.text)
