import os
import time
import requests
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('RENDER_API_KEY')
headers = {
    'Authorization': f'Bearer {api_key}', 
    'Accept': 'application/json'
}

cron_id = 'crn-d7iorptckfvc73faldug'
job_id = 'job-d80lvht0lvsc738r2idg'

print("Polling job status...")
for _ in range(30):
    res = requests.get(f'https://api.render.com/v1/services/{cron_id}/jobs/{job_id}', headers=headers)
    if res.status_code == 200:
        status = res.json().get('status')
        print(f"Status: {status}")
        if status in ['succeeded', 'failed', 'canceled']:
            break
    time.sleep(5)
