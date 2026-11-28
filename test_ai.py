import os
import time
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / "assets" / ".env")
api_key = os.getenv("GEMINI_API_KEY")

url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3.6-flash:generateContent?key={api_key}"

payload = {
    "contents": [{"parts": [{"text": "Say Hello"}]}]
}

print("Testing direct REST API call...")
start = time.time()
try:
    resp = requests.post(url, json=payload, timeout=8)
    print(f"Status Code: {resp.status_code} in {round(time.time() - start, 2)}s")
    if resp.status_code == 200:
        data = resp.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        print("Success! Reply:", text.strip())
    else:
        print("Response:", resp.text[:200])
except Exception as e:
    print(f"Error after {round(time.time() - start, 2)}s: {e}")
