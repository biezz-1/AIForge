import urllib.request
import json
import ssl

API_KEY = "sk-cp-AdjG_8EPL_B1QTjumZSoZvl_YVYN_kpehKV2zg0F07uR-7Q_AHvdqiWIRcW0cN6NhnTMy83lr0DxOXSlsqUjB7qsQvf6HHFPKuKO0cLtYaNQhEYhrbPZ-nA"
URL = "https://api.minimax.io/v1/text/chatcompletion_pro"

MODELS_TO_TEST = [
    "abab5.5-chat",
    "abab6.5-chat",
    "abab6.5s-chat"
]

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "User-Agent": "AIForge3D-Debugger/1.0"
}

context = ssl.create_default_context()
context.check_hostname = False
context.verify_mode = ssl.CERT_NONE

for model in MODELS_TO_TEST:
    print(f"\n--- Testing Model: {model} on PRO Endpoint ---")
    payload = {
        "model": model,
        "messages": [
            {
                "sender_type": "USER",
                "sender_name": "User",
                "text": "Hello"
            }
        ],
        "temperature": 0.7,
        "bot_setting": [
            {
                "bot_name": "MM Assistant",
                "content": "You are a helpful assistant."
            }
        ],
        "reply_constraints": {
            "sender_type": "BOT",
            "sender_name": "MM Assistant"
        }
    }

    try:
        req = urllib.request.Request(URL, data=json.dumps(payload).encode('utf-8'), headers=headers, method="POST")
        with urllib.request.urlopen(req, context=context) as response:
            body = response.read().decode('utf-8')
            data = json.loads(body)
            
            base_resp = data.get("base_resp", {})
            status_msg = base_resp.get("status_msg", "Unknown")
            status_code = base_resp.get("status_code", -1)
            
            print(f"Status Code: {status_code}")
            print(f"Message: {status_msg}")
            
            if status_code == 0 or (status_code == 1000 and "success" in status_msg.lower()):
                print(f"SUCCESS! Model {model} is working.")
            elif "insufficient balance" in status_msg:
                 print(f"FAILED: Insufficient Balance for {model}")
            else:
                 print(f"FAILED: {status_msg}")
                 
    except Exception as e:
        print(f"Error testing {model}: {e}")
        if hasattr(e, 'read'):
            print(e.read().decode('utf-8'))
