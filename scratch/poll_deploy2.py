import os
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}
srv_id = 'srv-d7iv249o3t8c73b21870'

res = requests.get(f'https://api.render.com/v1/services/{srv_id}/deploys', headers=headers)
latest = res.json()[0]['deploy']
print(f"Deploy ID: {latest['id']}")
print(f"Commit: {latest['commit']['id']} - {latest['commit']['message']}")
print(f"Status: {latest['status']}")
print(f"Finished At: {latest.get('finishedAt')}")
