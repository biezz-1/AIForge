import urllib.request
import json
import ssl

API_KEY = "sk-cp-AdjG_8EPL_B1QTjumZSoZvl_YVYN_kpehKV2zg0F07uR-7Q_AHvdqiWIRcW0cN6NhnTMy83lr0DxOXSlsqUjB7qsQvf6HHFPKuKO0cLtYaNQhEYhrbPZ-nA"
URL = "https://api.minimax.io/v1/text/chatcompletion_v2"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "User-Agent": "AIForge3D-Debugger/1.0"
}

payload = {
    "model": "MiniMax-Text-01",
    "messages": [{"role": "user", "content": "Hello"}],
    "temperature": 0.7
}

print(f"Testing API Key against {URL}")
print(f"Model: {payload['model']}")

try:
    req = urllib.request.Request(URL, data=json.dumps(payload).encode('utf-8'), headers=headers, method="POST")
    # Bypass SSL verification for testing context if needed (usually fine in python context)
    context = ssl.create_default_context()
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE
    
    with urllib.request.urlopen(req, context=context) as response:
        print(f"Status: {response.status}")
        print(response.read().decode('utf-8'))
except urllib.error.HTTPError as e:
    print(f"HTTP Error: {e.code}")
    print(e.read().decode('utf-8'))
except Exception as e:
    print(f"Error: {e}")
