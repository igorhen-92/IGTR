import requests

try:
    print("Testing /api/v1/health/market_data...")
    res = requests.get('https://igtr-sovereign-dash.onrender.com/api/v1/health/market_data', timeout=10)
    print(f"Status Code: {res.status_code}")
    print(f"Response: {res.text}")
    
    print("\nTesting / (Cockpit)...")
    res_root = requests.get('https://igtr-sovereign-dash.onrender.com/', timeout=10)
    print(f"Status Code: {res_root.status_code}")
    if res_root.status_code == 200 and 'html' in res_root.text.lower():
        print("Cockpit HTML Loaded OK.")
    else:
        print("Cockpit load failed.")
except Exception as e:
    print(f"Error during smoke test: {e}")
