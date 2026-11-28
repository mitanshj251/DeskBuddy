from dotenv import load_dotenv
from pathlib import Path
import os
from google import genai

load_dotenv(Path(__file__).parent / "assets" / ".env")
key = os.getenv("GEMINI_API_KEY")

client = genai.Client(api_key=key)

test_models = [
    "gemini-3.7-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-2.5-flash",
]

for m in test_models:
    print(f"Testing {m}...", end=" ", flush=True)
    try:
        res = client.models.generate_content(
            model=m,
            contents="Say 'Ready' in one word."
        )
        print(f"✅ Success! Response: {res.text.strip()}")
    except Exception as e:
        err = str(e)
        if "503" in err:
            print("❌ 503 Busy")
        else:
            print(f"❌ Error: {err[:60]}...")
