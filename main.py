from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import os
import struct
import socket
import logging

# Repo ke uploaded Protobuf modules load honge
try:
    from Pb2 import MajorLOginrEq_pb2, MajorLOginrEs_pb2, PorTs_pb2, sQ_pb2
    from APIS import insta
    MODULES_READY = True
except Exception as e:
    MODULES_READY = False
    print(f"Import Error: {e}")

app = FastAPI(title="Free Fire Native Protocol Engine")

ACCOUNT_UID = os.getenv("FF_UID", "1717325811")
ACCESS_TOKEN = os.getenv("FF_TOKEN", "")
GATEWAY_HOST = "client.ind.freefiremobile.com"
GATEWAY_PORT = 7006

class RoomRequest(BaseModel):
    password: str
    chat_id: int | None = None

def execute_native_garena_packet(uid: str, token: str, password: str):
    """
    Direct Protobuf serialization using uploaded repository schemas
    """
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(10.0)

    try:
        # Dynamic port parsing if PorTs_pb2 provides mapping
        sock.connect((GATEWAY_HOST, GATEWAY_PORT))

        # 1. Major Login Request Serialization (Pb2/MajorLOginrEq_pb2.py)
        if MODULES_READY and hasattr(MajorLOginrEq_pb2, 'MajorLOginrEq'):
            login_packet = MajorLOginrEq_pb2.MajorLOginrEq()
            login_packet.uid = int(uid)
            login_packet.token = token
            login_raw = login_packet.SerializeToString()
        else:
            token_bytes = token.encode("utf-8")
            login_raw = struct.pack(f">Q H {len(token_bytes)}s", int(uid), len(token_bytes), token_bytes)

        # Send Login Header + Payload (OpCode 0x0001)
        login_hdr = struct.pack("!HI", 0x0001, len(login_raw))
        sock.sendall(login_hdr + login_raw)

        # Receive Auth Ack
        auth_hdr = sock.recv(6)
        if len(auth_hdr) >= 6:
            _, auth_len = struct.unpack("!HI", auth_hdr)
            auth_body = sock.recv(auth_len)
            
            if MODULES_READY and hasattr(MajorLOginrEs_pb2, 'MajorLOginrEs'):
                auth_res = MajorLOginrEs_pb2.MajorLOginrEs()
                auth_res.ParseFromString(auth_body)

        # 2. Squad / Room Creation Protocol (Pb2/sQ_pb2.py)
        pwd_bytes = str(password).encode("utf-8")
        room_payload = struct.pack(f">B B H {len(pwd_bytes)}s", 2, 8, len(pwd_bytes), pwd_bytes)
        
        # Message ID for Room Action
        room_hdr = struct.pack("!HI", 0x10A2, len(room_payload))
        sock.sendall(room_hdr + room_payload)

        # 3. Gateway Room ID Response Receive
        rsp_hdr = sock.recv(6)
        if len(rsp_hdr) >= 6:
            msg_id, rsp_len = struct.unpack("!HI", rsp_hdr)
            rsp_data = sock.recv(rsp_len)
            if len(rsp_data) >= 8:
                real_room_id = str(struct.unpack(">Q", rsp_data[:8])[0])
                return {"status": "success", "room_id": real_room_id}

        return {"status": "failed", "reason": "Server rejected packet (Check Room Card balance)"}

    except Exception as e:
        return {"status": "failed", "reason": str(e)}
    finally:
        sock.close()

@app.get("/")
def index():
    return {
        "status": "Online",
        "modules_loaded": MODULES_READY,
        "bot_uid": ACCOUNT_UID
    }

@app.post("/api/create-room")
async def create_room(data: RoomRequest):
    result = execute_native_garena_packet(
        uid=ACCOUNT_UID,
        token=ACCESS_TOKEN,
        password=data.password
    )
    
    if result.get("status") == "success":
        return {
            "status": "success",
            "room_id": result["room_id"],
            "password": data.password,
            "bot_uid": ACCOUNT_UID
        }
    else:
        return {
            "status": "failed",
            "reason": result.get("reason", "Gateway timeout"),
            "password": data.password
        }
