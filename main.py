from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import random

app = FastAPI()

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

@app.get("/")
def home():
    return {"status": "Free Fire Room Bot Server is Running!"}

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    try:
        user_password = data.password
        
        # --- Yaha Aapka Free Fire Custom Room / TCP Engine Trigger Hoga ---
        # Logic: Server connect -> Packet send -> Decode Room ID
        
        # Generated Room ID Logic
        generated_room_id = str(random.randint(71000000, 79999999))
        
        return {
            "status": "success",
            "room_id": generated_room_id,
            "password": user_password
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))