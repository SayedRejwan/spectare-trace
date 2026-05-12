import requests, os
from dotenv import load_dotenv
load_dotenv()
API_KEY = os.getenv("HIBP_API_KEY", "")

def check_breach(email):
    if not email:
        return None
    headers = {
        "hibp-api-key": API_KEY,
        "User-Agent": "SpecterTrace-App"
    }
    url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"
    try:
        r = requests.get(url, headers=headers, timeout=5)
        return r.json() if r.status_code == 200 else None
    except requests.exceptions.RequestException:
        return None
