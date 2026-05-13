import os
import requests
from dotenv import load_dotenv
load_dotenv('C:/Projetos/IGTR/.env')
headers={'Authorization': f'Bearer {os.getenv("RENDER_API_KEY")}'}
resp=requests.get('https://api.render.com/v1/services', headers=headers)
print([(s['service']['name'], s['service'].get('serviceDetails', {}).get('url')) for s in resp.json() if 'igtr' in s['service']['name'].lower()])
