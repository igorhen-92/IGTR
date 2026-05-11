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

cron_id = 'crn-d7iorptckfvc73faldug'
web_id = 'srv-d7er19favr4c73d53910'
res = requests.get(f'https://api.render.com/v1/services/{web_id}/env-vars', headers=headers)

target_vars = []
web_vars = []

sync_key = os.getenv('SYNC_API_KEY', 'igtr_sync_cron_v1')

if res.status_code == 200:
    for item in res.json():
        ev = item.get('envVar', {})
        k = ev.get('key')
        v = ev.get('value')
        
        if not k:
            continue
            
        if k in ['DATABASE_URL', 'OPENAI_API_KEY', 'TELEGRAM_BOT_TOKEN', 'MAKE_WEBHOOK_URL', 'ALLOWED_USER_ID', 'PYTHON_VERSION']:
            target_vars.append({"envVar": {"key": k, "value": v}})
            
        if k != 'SYNC_API_KEY':
            web_vars.append({"envVar": {"key": k, "value": v}})

target_vars.append({"envVar": {"key": "SYNC_API_KEY", "value": sync_key}})
web_vars.append({"envVar": {"key": "SYNC_API_KEY", "value": sync_key}})

print('Updating Web Service Env Vars...')
res_web = requests.put(f'https://api.render.com/v1/services/{web_id}/env-vars', headers=headers, json=web_vars)
if res_web.status_code in [200, 201]:
    print('Web Service Updated successfully!')
else:
    print('Failed to update Web Service:', res_web.status_code, res_web.text)

print('Updating Cron Service Env Vars...')
res_cron = requests.put(f'https://api.render.com/v1/services/{cron_id}/env-vars', headers=headers, json=target_vars)
if res_cron.status_code in [200, 201]:
    print('Cron Service Updated successfully!')
else:
    print('Failed to update Cron Service:', res_cron.status_code, res_cron.text)
