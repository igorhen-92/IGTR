import os, requests, json
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}

services = {
    'igtr-sovereign-dash': 'srv-d7er19favr4c73d53910',
    'climb-2-0-api': 'srv-d7iv249o3t8c73b21870',
    'igtr-worker': 'srv-d7ffr9d8nd3s73dsf2eg',
    'IGTR-cron': 'crn-d7iorptckfvc73faldug',
}

for name, sid in services.items():
    print(f"=== {name} ({sid}) ===")
    
    # Get latest deploys
    url = f"https://api.render.com/v1/services/{sid}/deploys?limit=3"
    res = requests.get(url, headers=headers)
    if res.status_code == 200:
        deploys = res.json()
        for d in deploys:
            dep = d.get('deploy', d)
            dep_id = dep.get('id', '?')
            status = dep.get('status', '?')
            commit = dep.get('commit', {})
            commit_id = commit.get('id', '?')[:8] if isinstance(commit, dict) else '?'
            created = dep.get('createdAt', '?')[:19]
            print(f"  Deploy: {dep_id} | Status: {status} | Commit: {commit_id} | Created: {created}")
    else:
        print(f"  Failed to get deploys: {res.status_code}")
    print()

# Check igtr-sovereign-dash endpoint
print("=== ENDPOINT HEALTH CHECKS ===")
endpoints = [
    ("igtr-sovereign-dash /", "https://igtr-sovereign-dash.onrender.com/"),
    ("igtr-sovereign-dash /api/v1/health/market_data", "https://igtr-sovereign-dash.onrender.com/api/v1/health/market_data"),
]

for name, url in endpoints:
    try:
        res = requests.get(url, timeout=30)
        print(f"  {name}: HTTP {res.status_code} | Length: {len(res.text)}")
        if res.status_code != 200:
            print(f"    Response: {res.text[:300]}")
    except Exception as e:
        print(f"  {name}: ERROR - {e}")
