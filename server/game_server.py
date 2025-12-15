import asyncio
import json
import uuid

from server.state import GameState
from server.game_loop import GameLoop

PLAYER_ID = 0
def create_player_id():
    global PLAYER_ID
    PLAYER_ID += 1
    id = "p_" + str(PLAYER_ID)
    return id

class GameServer:
    def __init__(self, host="0.0.0.0", port=9999):
        self.host = host
        self.port = port

        self.clients = {}        # player_id -> StreamWriter
        self.state = GameState()
        self.loop = GameLoop(self.state, self)
        
        
    async def handle_client(self, reader, writer):
        player_id = create_player_id()
        addr = writer.get_extra_info("peername")

        print(f"[JOIN] {player_id} from {addr}")

        self.clients[player_id] = writer
        self.state.add_player(player_id)

        try:
            while True:
                data = await reader.readline()
                if not data:
                    break

                msg = json.loads(data.decode())
                self.loop.enqueue_input(player_id, msg)

        except Exception as e:
            print(f"[ERROR] {player_id}: {e}")

        finally:
            print(f"[LEAVE] {player_id}")
            self.state.remove_player(player_id)
            del self.clients[player_id]
            writer.close()
            await writer.wait_closed()

    async def broadcast_state(self, payload: dict):
        data = (json.dumps(payload) + "\n").encode()

        for pid, writer in list(self.clients.items()):
            try:
                writer.write(data)
                await writer.drain()
            except Exception:
                print(f"[DROP] {pid}")
                del self.clients[pid]
    
    async def start(self):
        asyncio.create_task(self.loop.run())

        server = await asyncio.start_server(
            self.handle_client, self.host, self.port
        )

        print(f"[SERVER] Listening on {self.host}:{self.port}")

        async with server:
            await server.serve_forever()
