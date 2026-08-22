import struct

class CreateRoomReq:
    def __init__(self, password=""):
        self.password = str(password)
        self.mode = 2          # Clash Squad
        self.players = 8
        self.map_id = 1

    def SerializeToString(self):
        pwd_bytes = self.password.encode('utf-8')
        # Format: Mode(1B) + Players(1B) + Map(1B) + PwdLen(2B) + Pwd
        return struct.pack(f">B B B H {len(pwd_bytes)}s", self.mode, self.players, self.map_id, len(pwd_bytes), pwd_bytes)

class CreateRoomRsp:
    def __init__(self):
        self.room_id = 0
        self.result = -1

    def ParseFromString(self, data):
        if len(data) >= 8:
            self.room_id = struct.unpack(">Q", data[:8])[0]
            self.result = 0
