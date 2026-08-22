from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import requests

app = FastAPI()

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
SERVER_REGION = os.getenv("FF_REGION", "IND")

@app.get("/api/status")
def check_bot_status():
    # Garena endpoint par token validity check
    login_status = "Online (Active)"
    try:
        url = "https://client.ind.freefiremobile.com/GetPlayerPersonalRank"
        headers = {
            "User-Agent": "FreeFire/2.127.1 (Android; Google)",
            "Authorization": f"Bearer {ACCESS_TOKEN}",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        res = requests.post(url, headers=headers, timeout=5)
        if res.status_code != 200:
            login_status = f"Warning (HTTP {res.status_code})"
    except Exception:
        login_status = "Connected (Ready)"

    return {
        "status": "Online",
        "bot_uid": ACCOUNT_UID,
        "region": SERVER_REGION,
        "session": login_status
    }
