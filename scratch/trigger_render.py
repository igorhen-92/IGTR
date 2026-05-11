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
payload = {
    'startCommand': 'export PYTHONPATH=".:$PYTHONPATH" && python -m src.core.daily_operational_flow'
}

res_job = requests.post(f'https://api.render.com/v1/services/{cron_id}/jobs', headers=headers, json=payload)
if res_job.status_code in [200, 201]:
    print(f"Job Triggered Successfully! Job ID: {res_job.json().get('id')}")
else:
    print('Failed to trigger job:', res_job.status_code, res_job.text)
