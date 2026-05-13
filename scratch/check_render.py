import os
import requests
from dotenv import load_dotenv

load_dotenv('C:/Projetos/IGTR/.env')
render_api_key = os.getenv('RENDER_API_KEY')

headers = {
    'Authorization': f'Bearer {render_api_key}',
    'Accept': 'application/json'
}

print("Fetching Render services...")
resp = requests.get('https://api.render.com/v1/services', headers=headers)
if resp.status_code != 200:
    print("Error fetching services:", resp.text)
else:
    services = resp.json()
    for srv in services:
        service = srv.get('service', {})
        srv_id = service.get('id')
        name = service.get('name')
        repo = service.get('repo')
        url = service.get('url')
        print(f"Found Service: {name} ({srv_id}) - Repo: {repo} - URL: {url}")
        
        # Get deploys for this service
        deploys_resp = requests.get(f'https://api.render.com/v1/services/{srv_id}/deploys?limit=1', headers=headers)
        if deploys_resp.status_code == 200:
            deploys = deploys_resp.json()
            if deploys:
                deploy = deploys[0].get('deploy', {})
                print(f"  Latest Deploy ID: {deploy.get('id')}")
                print(f"  Status: {deploy.get('status')}")
                print(f"  Commit: {deploy.get('commit', {}).get('id')}")
                print(f"  CreatedAt: {deploy.get('createdAt')}")
                print(f"  FinishedAt: {deploy.get('finishedAt')}")
            else:
                print("  No deploys found.")
        else:
            print("  Error fetching deploys.")
