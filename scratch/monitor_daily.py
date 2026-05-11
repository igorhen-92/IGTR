import os
import requests
from dotenv import load_dotenv

load_dotenv()

# GET HEALTH
res_health = requests.get('https://igtr-sovereign-dash.onrender.com/api/v1/health/market_data')
health_data = res_health.json() if res_health.status_code == 200 else {}

print(f"Health Status: {health_data.get('status')}")
print(f"Last Bar: {health_data.get('last_bar')}")
print(f"Business Days Gap: {health_data.get('business_days_gap')}")

# GET LATEST CRON JOB STATUS
api_key = os.getenv('RENDER_API_KEY')
headers = {'Authorization': f'Bearer {api_key}', 'Accept': 'application/json'}
res_jobs = requests.get('https://api.render.com/v1/services/crn-d7iorptckfvc73faldug/jobs', headers=headers)
if res_jobs.status_code == 200:
    jobs = res_jobs.json()
    if jobs:
        latest_job = jobs[0].get('job', {})
        print(f"Latest Cron Job Status: {latest_job.get('status')}")
        print(f"Cron Job Finished At: {latest_job.get('finishedAt')}")
