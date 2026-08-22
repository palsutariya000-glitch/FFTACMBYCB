from fastapi import FastAPI
from pydantic import BaseModel
import os
import sys
import traceback

# Add current directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(BASE_DIR)

app = FastAPI(title="Free Fire Native Engine")

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
SERVER_REGION = os.getenv("FF_REGION", "IND")

# Load APIS.insta dynamically
insta_module = None
load_error = None

try:
    from APIS import insta
    insta_module = insta
except Exception as e:
    load_error = traceback.format_exc()

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

@app.get("/")
def home():
    return {
        "status": "Online",
        "insta_loaded": insta_module is not None,
        "load_error": load_error
    }

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    if insta_module is None:
        return {
            "status": "failed",
            "reason": f"Import Failed: {load_error}"
        }

    try:
        available_funcs = [f for f in dir(insta_module) if not f.startswith("__")]
        
        # Check standard callable functions in insta.py
        for func_name in ["create_room", "createRoom", "main", "send_request", "run"]:
            if hasattr(insta_module, func_name):
                target_func = getattr(insta_module, func_name)
                res = target_func(uid=ACCOUNT_UID, token=ACCESS_TOKEN, password=data.password)
                return {"status": "success", "room_id": str(res), "password": data.password}

        return {
            "status": "failed",
            "reason": f"insta.py loaded hai, available functions: {available_funcs}"
        }

    except Exception as e:
        return {
            "status": "failed",
            "reason": f"Execution Error: {traceback.format_exc()}"
        }
