import asyncio
import curses
from common.enums import Action


class InputHandler:
    def __init__(self, client, stdscr):
        self.client = client
        self.stdscr = stdscr
        
        # Map curses key codes to actions
        self.key_map = {
            curses.KEY_UP: Action.MOVE_UP.value,
            curses.KEY_DOWN: Action.MOVE_DOWN.value,
            curses.KEY_LEFT: Action.MOVE_LEFT.value,
            curses.KEY_RIGHT: Action.MOVE_RIGHT.value,
            ord(' '): Action.SHOOT.value,
            ord('q'): Action.QUIT.value,
            ord('Q'): Action.QUIT.value,
        }
    
    async def run(self):
        """Lắng nghe input từ keyboard"""
        while self.client.running:
            try:
                # Đọc key từ curses (non-blocking vì đã set nodelay)
                key = self.stdscr.getch()
                
                if key != -1:  # -1 = no key pressed
                    action = self.key_map.get(key)
                    
                    if action == "QUIT":
                        self.client.running = False
                        break
                    elif action:
                        self.client.send_action(action)
                
                # Ngủ ngắn để không chiếm hết CPU
                await asyncio.sleep(0.05)
                
            except Exception as e:
                print(f"Input error: {e}")
                break