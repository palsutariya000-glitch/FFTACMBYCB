from fastapi import FastAPI
from pydantic import BaseModel
import os
import struct
import socket
import logging
import traceback

app = FastAPI(title="Free Fire Custom Room Engine")

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
SERVER_REGION = os.getenv("FF_REGION", "IND")

GATEWAY_HOST = "client.ind.freefiremobile.com"
GATEWAY_PORT = 7006

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

def execute_create_room_protocol(uid: str, token: str, password: str):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(8.0)
    
    try:
        sock.connect((GATEWAY_HOST, GATEWAY_PORT))
        
        # 1. Login packet
        token_bytes = token.encode("utf-8")
        login_payload = struct.pack(f">Q H {len(token_bytes)}s", int(uid), len(token_bytes), token_bytes)
        login_hdr = struct.pack("!HI", 0x0001, len(login_payload))
        sock.sendall(login_hdr + login_payload)
        
        auth_hdr = sock.recv(6)
        if len(auth_hdr) >= 6:
            _, auth_len = struct.unpack("!HI", auth_hdr)
            _ = sock.recv(auth_len)
            
        # 2. Room packet
        pwd_bytes = str(password).encode("utf-8")
        room_payload = struct.pack(f">B B H {len(pwd_bytes)}s", 2, 8, len(pwd_bytes), pwd_bytes)
        room_hdr = struct.pack("!HI", 0x10A2, len(room_payload))
        sock.sendall(room_hdr + room_payload)
        
        # 3. Response read
        rsp_hdr = sock.recv(6)
        if len(rsp_hdr) >= 6:
            _, rsp_len = struct.unpack("!HI", rsp_hdr)
            raw = sock.recv(rsp_len)
            if len(raw) >= 8:
                return {"success": True, "room_id": str(struct.unpack(">Q", raw[:8])[0])}
                
        return {"success": False, "error": "Gateway dropped connection / No room card"}
        
    except socket.timeout:
        return {"success": False, "error": "Socket Timeout: Gateway did not reply"}
    except Exception as e:
        return {"success": False, "error": str(e)}
    finally:
        sock.close()

@app.get("/")
def home():
    return {"status": "Live", "bot_uid": ACCOUNT_UID}

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    result = execute_create_room_protocol(
        uid=ACCOUNT_UID,
        token=ACCESS_TOKEN,
        password=data.password
    )
    
    if result.get("success"):
        return {
            "status": "success",
            "room_id": result["room_id"],
            "password": data.password
        }
    else:
        return {
            "status": "failed",
            "reason": result.get("error", "Unknown error"),
            "password": data.password
        }
