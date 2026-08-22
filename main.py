from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import sys

# APIS folder ko path me add karein
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# insta.py aur Protobuf modules import karein
try:
    from APIS import insta
    MODULES_READY = True
except Exception as e:
    MODULES_READY = False
    print(f"Module Import Warning: {e}")

app = FastAPI(title="Free Fire Native Engine")

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
SERVER_REGION = os.getenv("FF_REGION", "IND")

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

@app.get("/")
def home():
    return {
        "status": "Online",
        "insta_module": MODULES_READY,
        "bot_uid": ACCOUNT_UID,
        "region": SERVER_REGION
    }

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    if not MODULES_READY:
        return {
            "status": "failed",
            "reason": "APIS/insta.py module load nahi ho paya"
        }

    try:
        # 1. insta.py ke core execution functions ko dynamic call karein
        if hasattr(insta, 'create_room'):
            res = insta.create_room(uid=ACCOUNT_UID, token=ACCESS_TOKEN, password=data.password)
            return {"status": "success", "room_id": str(res), "password": data.password}

        elif hasattr(insta, 'send_request'):
            res = insta.send_request(uid=ACCOUNT_UID, token=ACCESS_TOKEN, action="create_room", password=data.password)
            return {"status": "success", "room_id": str(res), "password": data.password}

        elif hasattr(insta, 'main'):
            res = insta.main(uid=ACCOUNT_UID, token=ACCESS_TOKEN, password=data.password)
            return {"status": "success", "room_id": str(res), "password": data.password}

        else:
            # insta.py ke internal functions list karke return karega
            available_funcs = [f for f in dir(insta) if not f.startswith("__")]
            return {
                "status": "failed",
                "reason": f"insta.py loaded hai par function name match nahi hua. Available functions: {available_funcs}"
            }

    except Exception as e:
        return {
            "status": "failed",
            "reason": f"insta.py execution error: {str(e)}"
        }
