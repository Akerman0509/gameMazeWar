import asyncio
from common.constants import TICK_RATE
from collections import deque

class GameLoop:
    def __init__(self, state, server):
        self.state = state
        self.server = server
        self.input_queue = deque()

    def enqueue_input(self, player_id, msg):
        self.input_queue.append((player_id, msg))

    def process_inputs(self):
        while self.input_queue:
            player_id, msg = self.input_queue.popleft()

            if msg["type"] != "input":
                continue

            action = msg.get("action")
            self.state.apply_action(player_id, action)

    async def run(self):
        while True:
            await asyncio.sleep(TICK_RATE)

            self.state.tick += 1

            self.process_inputs()
            self.state.update_bullets()
            


            payload = {
                "type": "state",
                "data": self.state.serialize()
            }

            await self.server.broadcast_state(payload)