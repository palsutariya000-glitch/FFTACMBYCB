from fastapi import FastAPI
from pydantic import BaseModel
import os
import struct
import socket

# Direct safe import
try:
    from Pb2 import room_pb2
    MODULES_READY = True
except Exception as e:
    MODULES_READY = False
    print(f"Module load warning: {e}")

app = FastAPI(title="Free Fire Custom Room Engine")

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
GATEWAY_HOST = "client.ind.freefiremobile.com"
GATEWAY_PORT = 7006

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

@app.get("/")
def index():
    return {
        "status": "Online",
        "modules_loaded": MODULES_READY,
        "bot_uid": ACCOUNT_UID
    }

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(8.0)
    
    try:
        sock.connect((GATEWAY_HOST, GATEWAY_PORT))
        
        # 1. Login packet using room_pb2
        if MODULES_READY:
            login = room_pb2.LoginReq()
            login.account_id = int(ACCOUNT_UID)
            login.token = ACCESS_TOKEN
            login_bytes = login.SerializeToString()
        else:
            token_b = ACCESS_TOKEN.encode('utf-8')
            login_bytes = struct.pack(f">Q H {len(token_b)}s", int(ACCOUNT_UID), len(token_b), token_b)
            
        login_hdr = struct.pack("!HI", 0x0001, len(login_bytes))
        sock.sendall(login_hdr + login_bytes)
        
        auth_hdr = sock.recv(6)
        if len(auth_hdr) >= 6:
            _, auth_len = struct.unpack("!HI", auth_hdr)
            _ = sock.recv(auth_len)
            
        # 2. Create room packet using room_pb2
        if MODULES_READY:
            room = room_pb2.CreateRoomReq(password=data.password)
            room_bytes = room.SerializeToString()
        else:
            pwd_b = str(data.password).encode('utf-8')
            room_bytes = struct.pack(f">B B H {len(pwd_b)}s", 2, 8, len(pwd_b), pwd_b)
            
        room_hdr = struct.pack("!HI", 0x10A2, len(room_bytes))
        sock.sendall(room_hdr + room_bytes)
        
        # 3. Read response
        rsp_hdr = sock.recv(6)
        if len(rsp_hdr) >= 6:
            _, rsp_len = struct.unpack("!HI", rsp_hdr)
            raw_rsp = sock.recv(rsp_len)
            if len(raw_rsp) >= 8:
                real_room_id = str(struct.unpack(">Q", raw_rsp[:8])[0])
                return {
                    "status": "success",
                    "room_id": real_room_id,
                    "password": data.password,
                    "bot_uid": ACCOUNT_UID
                }
                
        return {"status": "failed", "reason": "Gateway rejected packet (Check Room Cards)"}
        
    except Exception as e:
        return {"status": "failed", "reason": str(e)}
    finally:
        sock.close()
