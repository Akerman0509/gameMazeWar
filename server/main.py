import asyncio
from server.game_server import GameServer

async def main():
    server = GameServer(host="0.0.0.0", port=9999)
    await server.start()

asyncio.run(main())