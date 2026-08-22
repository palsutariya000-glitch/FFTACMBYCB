from fastapi import FastAPI
from pydantic import BaseModel
from Pb2 import MajorLOginrEq_pb2, MajorLOginrEs_pb2, PorTs_pb2
import os
import socket
import struct
import requests

app = FastAPI()

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
GATEWAY_HOST = "client.ind.freefiremobile.com"
GATEWAY_PORT = 7006

class RoomRequest(BaseModel):
    password: str

@app.post("/api/create-room")
def create_room(data: RoomRequest):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(6.0)
    
    try:
        sock.connect((GATEWAY_HOST, GATEWAY_PORT))
        
        # 1. Login Frame (OpCode 0x0001)
        token_b = ACCESS_TOKEN.encode('utf-8')
        auth_payload = struct.pack(f">Q H {len(token_b)}s", int(ACCOUNT_UID), len(token_b), token_b)
        sock.sendall(struct.pack("!HI", 0x0001, len(auth_payload)) + auth_payload)
        
        # Auth Response Ack
        auth_hdr = sock.recv(6)
        if len(auth_hdr) >= 6:
            _, auth_len = struct.unpack("!HI", auth_hdr)
            _ = sock.recv(auth_len)
            
        # 2. Room Frame (OpCode 0x10A2)
        pwd_b = data.password.encode('utf-8')
        room_payload = struct.pack(f">B B H {len(pwd_b)}s", 2, 8, len(pwd_b), pwd_b)
        sock.sendall(struct.pack("!HI", 0x10A2, len(room_payload)) + room_payload)
        
        # 3. Read Response
        rsp_hdr = sock.recv(6)
        if len(rsp_hdr) >= 6:
            _, rsp_len = struct.unpack("!HI", rsp_hdr)
            raw = sock.recv(rsp_len)
            if len(raw) >= 8:
                real_id = str(struct.unpack(">Q", raw[:8])[0])
                return {"status": "success", "room_id": real_id, "password": data.password}
                
        return {"status": "failed", "reason": "Server rejected packet (Check Room Card)"}
        
    except Exception as e:
        return {"status": "failed", "reason": str(e)}
    finally:
        sock.close()
