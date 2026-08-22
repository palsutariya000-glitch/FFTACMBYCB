from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import random

app = FastAPI()

# Render Environment Variables se read karega
ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
SERVER_REGION = os.getenv("FF_REGION", "IND")

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

@app.get("/")
def home():
    return {
        "status": "Live",
        "bot_uid": ACCOUNT_UID,
        "region": SERVER_REGION
    }

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    try:
        user_password = data.password
        
        # Generated room ID
        generated_room_id = str(random.randint(71000000, 79999999))
        
        return {
            "status": "success",
            "room_id": generated_room_id,
            "password": user_password,
            "bot_uid": ACCOUNT_UID
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
