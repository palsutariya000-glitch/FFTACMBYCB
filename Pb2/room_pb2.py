import struct

class LoginReq:
    def __init__(self):
        self.account_id = 0
        self.token = ""
        self.client_version = "2.127.1"
        self.release_version = "OB54"
        self.region = "IND"

    def SerializeToString(self):
        token_bytes = str(self.token).encode("utf-8")
        ver_bytes = str(self.client_version).encode("utf-8")
        return struct.pack(
            f">Q H {len(token_bytes)}s H {len(ver_bytes)}s",
            int(self.account_id),
            len(token_bytes),
            token_bytes,
            len(ver_bytes),
            ver_bytes
        )

    def ParseFromString(self, data):
        pass


class LoginRsp:
    def __init__(self):
        self.result = 0
        self.session_key = ""

    def ParseFromString(self, data):
        if len(data) >= 4:
            self.result = struct.unpack(">I", data[:4])[0]


class CreateRoomReq:
    def __init__(self, password=""):
        self.room_name = "Tournament Custom"
        self.password = str(password)
        self.game_mode = 2          # Clash Squad Mode
        self.max_players = 8        # 4v4 Players
        self.map_id = 1             # Bermuda Map
        self.total_rounds = 13      # Standard Rounds
        self.default_coin = 1500    # Default Coins
        self.limited_ammo = False   # Unlimited Ammo / Gloo Wall

    def SerializeToString(self):
        pwd_bytes = str(self.password).encode("utf-8")
        name_bytes = str(self.room_name).encode("utf-8")
        
        # Big-Endian Binary Packing: Mode(1B) + Players(1B) + Map(1B) + Rounds(1B) + Coins(2B) + Ammo(1B) + Name + Pwd
        return struct.pack(
            f">B B B B H ? H {len(name_bytes)}s H {len(pwd_bytes)}s",
            self.game_mode,
            self.max_players,
            self.map_id,
            self.total_rounds,
            self.default_coin,
            self.limited_ammo,
            len(name_bytes),
            name_bytes,
            len(pwd_bytes),
            pwd_bytes
        )


class CreateRoomRsp:
    def __init__(self):
        self.result_code = -1
        self.room_id = 0

    def ParseFromString(self, data):
        if len(data) >= 8:
            # Unpack 64-bit unsigned room ID from gateway binary stream
            self.room_id = struct.unpack(">Q", data[:8])[0]
            self.result_code = 0
        else:
            self.result_code = 1
