import os, requests
from dotenv import load_dotenv
load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}

services = {
    'igtr-sovereign-dash': 'srv-d7er19favr4c73d53910',
    'igtr-worker': 'srv-d7ffr9d8nd3s73dsf2eg',
}

for name, sid in services.items():
    print(f"=== LOGS: {name} ===")
    url = f"https://api.render.com/v1/services/{sid}/logs?limit=80&direction=backward"
    res = requests.get(url, headers=headers)
    if res.status_code == 200:
        logs = res.json()
        for entry in logs:
            log = entry.get('log', entry)
            ts = log.get('timestamp', '?')[:19]
            msg = log.get('message', str(log))
            level = log.get('level', '')
            # Only show errors/warnings or important lines
            lower_msg = msg.lower()
            if any(k in lower_msg for k in ['error', 'traceback', 'exception', 'failed', 'warning', 'critical', 'import', 'module', 'no module', 'cannot', 'unable', 'killed', 'oom', 'restart', 'crash']):
                print(f"  [{ts}] [{level}] {msg[:200]}")
        # Also show last 10 lines regardless
        print(f"\n  --- LAST 10 LINES ---")
        for entry in logs[-10:]:
            log = entry.get('log', entry)
            ts = log.get('timestamp', '?')[:19]
            msg = log.get('message', str(log))
            print(f"  [{ts}] {msg[:200]}")
    else:
        print(f"  Failed: {res.status_code} {res.text[:200]}")
    print()
