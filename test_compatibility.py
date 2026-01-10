import urllib.request
import json
import ssl

API_KEY = "sk-cp-AdjG_8EPL_B1QTjumZSoZvl_YVYN_kpehKV2zg0F07uR-7Q_AHvdqiWIRcW0cN6NhnTMy83lr0DxOXSlsqUjB7qsQvf6HHFPKuKO0cLtYaNQhEYhrbPZ-nA"
URL = "https://api.minimax.io/v1/text/chatcompletion_v2"

context = ssl.create_default_context()
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE

tests = [
    {
        "name": "Minimal Payload",
        "payload": {
            "model": "MiniMax-M2.1",
            "messages": [{"role": "user", "content": "Hello"}]
        }
    },
    {
        "name": "With max_output_tokens",
        "payload": {
            "model": "MiniMax-M2.1",
            "messages": [{"role": "user", "content": "Hello"}],
            "max_output_tokens": 2048
        }
    },
    {
        "name": "With max_tokens (OpenAI Style)",
        "payload": {
            "model": "MiniMax-M2.1",
            "messages": [{"role": "user", "content": "Hello"}],
            "max_tokens": 2048
        }
    },
    {
        "name": "With User-Agent Header",
        "headers": {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "User-Agent": "AIForge3D-Blender/1.0.0"
        },
        "payload": {
            "model": "MiniMax-M2.1",
            "messages": [{"role": "user", "content": "Hello"}]
        }
    }
]

for test in tests:
    print(f"\n--- Running: {test['name']} ---")
    headers = test.get("headers", {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    })
    
    try:
        req = urllib.request.Request(URL, data=json.dumps(test["payload"]).encode('utf-8'), headers=headers, method="POST")
        with urllib.request.urlopen(req, context=context) as response:
            body = response.read().decode('utf-8')
            data = json.loads(body)
            base_resp = data.get("base_resp", {})
            print(f"Status Code: {base_resp.get('status_code')}")
            print(f"Message: {base_resp.get('status_msg')}")
    except Exception as e:
        print(f"Error: {e}")
        if hasattr(e, 'read'):
            print(e.read().decode('utf-8'))
