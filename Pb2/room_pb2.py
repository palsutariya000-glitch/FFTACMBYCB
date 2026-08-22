# Generated / Simplified Protobuf binary serializer for Custom Room
import struct

class LoginReq:
    def __init__(self):
        self.account_id = 0
        self.token = ""
        self.client_version = "2.127.1"
        self.release_version = "OB54"
        self.region = "IND"

    def SerializeToString(self):
        token_bytes = self.token.encode('utf-8')
        ver_bytes = self.client_version.encode('utf-8')
        # Binary packing: UID (8 bytes) + Token len (2 bytes) + Token + Version len (2 bytes) + Version
        payload = struct.pack(f">Q H {len(token_bytes)}s H {len(ver_bytes)}s", 
                              int(self.account_id), 
                              len(token_bytes), 
                              token_bytes, 
                              len(ver_bytes), 
                              ver_bytes)
        return payload

class CreateRoomReq:
    def __init__(self):
        self.room_name = "Tournament Room"
        self.password = ""
        self.game_mode = 2
        self.max_players = 8
        self.map_id = 1

    def SerializeToString(self):
        pwd_bytes = self.password.encode('utf-8')
        name_bytes = self.room_name.encode('utf-8')
        # Binary packing: Mode (1 byte) + Players (1 byte) + Map (1 byte) + Name + Pwd
        payload = struct.pack(f">B B B H {len(name_bytes)}s H {len(pwd_bytes)}s",
                              self.game_mode,
                              self.max_players,
                              self.map_id,
                              len(name_bytes),
                              name_bytes,
                              len(pwd_bytes),
                              pwd_bytes)
        return payload

class CreateRoomRsp:
    def __init__(self):
        self.room_id = 0

    def ParseFromString(self, data):
        if len(data) >= 8:
            # Unpack first 8-byte big-endian uint64 room ID
            self.room_id = struct.unpack(">Q", data[:8])[0]
        else:
            self.room_id = 0
