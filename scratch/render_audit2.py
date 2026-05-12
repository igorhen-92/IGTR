import os, requests, json
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}

sid = 'srv-d7er19favr4c73d53910'

# Try events endpoint
url = f'https://api.render.com/v1/services/{sid}/events?limit=20'
res = requests.get(url, headers=headers)
print(f"Events API: {res.status_code}")
if res.status_code == 200:
    for ev in res.json():
        event = ev.get('event', ev)
        ev_type = event.get('type', '?')
        ev_status = event.get('statusCode', '?')
        ev_details = str(event.get('details', ''))[:200]
        ev_ts = str(event.get('timestamp', '?'))[:19]
        print(f"  [{ev_ts}] Type: {ev_type} | Status: {ev_status} | {ev_details}")
else:
    print(res.text[:300])

print()

# Check deploy logs
dep_id = 'dep-d81hai67r5hc73aa2s5g'
url2 = f'https://api.render.com/v1/deploys/{dep_id}/logs'
res2 = requests.get(url2, headers=headers)
print(f"Deploy Logs API: {res2.status_code}")
if res2.status_code == 200:
    for log in res2.json()[-20:]:
        print(f"  {log}")
else:
    print(res2.text[:300])

print()

# Direct health check of multiple endpoints  
print("=== COMPREHENSIVE ENDPOINT CHECK ===")
endpoints = [
    ("Dashboard /", "https://igtr-sovereign-dash.onrender.com/"),
    ("Health market_data", "https://igtr-sovereign-dash.onrender.com/api/v1/health/market_data"),
    ("API / (climb)", "https://climb-2-0-api.onrender.com/"),
]

for name, url in endpoints:
    try:
        res = requests.get(url, timeout=30)
        body = res.text[:300]
        print(f"  {name}: HTTP {res.status_code}")
        if res.status_code != 200:
            print(f"    Body: {body}")
        else:
            # Check for error messages in response
            if 'error' in body.lower() or 'traceback' in body.lower():
                print(f"    [!] ERROR FOUND IN RESPONSE: {body}")
            else:
                print(f"    OK (length: {len(res.text)})")
    except Exception as e:
        print(f"  {name}: TIMEOUT/ERROR - {e}")
