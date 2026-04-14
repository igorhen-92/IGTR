import requests
import json

# Test script for Inbound Command
URL = "http://127.0.0.1:8000/api/v9/inbound"

def test_inbound():
    # 1. Get Token (Admin)
    login_res = requests.post("http://127.0.0.1:8000/api/login", json={
        "username": "admin_root",
        "password": "admin_password_v8"
    })
    token = login_res.json()["access_token"]
    
    # 2. Send Command
    headers = {"Authorization": f"Bearer {token}"}
    payload = {"command": "STATUS_CHECK"}
    
    res = requests.post(URL, json=payload, headers=headers)
    print(f"🎮 Inbound Test Response: {res.status_code} - {res.json()}")

if __name__ == "__main__":
    test_inbound()
