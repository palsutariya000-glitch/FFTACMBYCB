from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import struct
import socket
import logging

try:
    from Pb2.room_pb2 import LoginReq, CreateRoomReq, CreateRoomRsp
    PROTO_READY = True
except Exception as e:
    PROTO_READY = False

app = FastAPI(title="Free Fire Custom Room Engine")

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
SERVER_REGION = os.getenv("FF_REGION", "IND")

GATEWAY_HOST = "client.ind.freefiremobile.com"
GATEWAY_PORT = 7006

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

def execute_create_room_protocol(uid: str, token: str, password: str) -> str:
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10.0)
    
    try:
        sock.connect((GATEWAY_HOST, GATEWAY_PORT))
        
        # 1. Login Packet Dispatch
        login = LoginReq()
        login.account_id = int(uid)
        login.token = token
        login_raw = login.SerializeToString()
        
        # Header: [MsgID: 0x0001] + [Length]
        hdr_login = struct.pack("!HI", 0x0001, len(login_raw))
        sock.sendall(hdr_login + login_raw)
        
        auth_rsp_hdr = sock.recv(6)
        if len(auth_rsp_hdr) >= 6:
            _, auth_len = struct.unpack("!HI", auth_rsp_hdr)
            _ = sock.recv(auth_len)
            
        # 2. Create Room Packet Dispatch
        room = CreateRoomReq()
        room.password = str(password)
        room_raw = room.SerializeToString()
        
        # Header: [MsgID: 0x10A2] + [Length]
        hdr_room = struct.pack("!HI", 0x10A2, len(room_raw))
        sock.sendall(hdr_room + room_raw)
        
        # 3. Read Gateway Room ID Response
        rsp_hdr = sock.recv(6)
        if len(rsp_hdr) >= 6:
            _, rsp_len = struct.unpack("!HI", rsp_hdr)
            rsp_payload = sock.recv(rsp_len)
            
            rsp_obj = CreateRoomRsp()
            rsp_obj.ParseFromString(rsp_payload)
            if rsp_obj.room_id > 0:
                return str(rsp_obj.room_id)
                
        raise Exception("Gateway rejected creation packet")
    finally:
        sock.close()

@app.get("/")
def home():
    return {"status": "Live", "proto_module": PROTO_READY, "bot_uid": ACCOUNT_UID}

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    try:
        room_id = execute_create_room_protocol(
            uid=ACCOUNT_UID,
            token=ACCESS_TOKEN,
            password=data.password
        )
        return {
            "status": "success",
            "room_id": room_id,
            "password": data.password,
            "bot_uid": ACCOUNT_UID
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
