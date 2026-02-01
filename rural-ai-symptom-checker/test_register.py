import requests
import json

# Test register endpoint
url = "http://localhost:8000/auth/register"
data = {
    "email": "test2@example.com",
    "password": "test123456"
}

headers = {
    "Content-Type": "application/json"
}

try:
    response = requests.post(url, data=json.dumps(data), headers=headers)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"Error: {e}")