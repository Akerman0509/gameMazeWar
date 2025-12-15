import asyncio
import json
import curses
from client.renderer import Renderer
from client.input_handler import InputHandler

SERVER_HOST = "127.0.0.1"
SERVER_PORT = 9999

class GameClient:
    def __init__(self, host, port, stdscr):
        self.host = host
        self.port = port
        self.reader = None
        self.writer = None
        self.renderer = Renderer()
        self.stdscr = stdscr
        self.input_handler = None
        self.running = True
    
    async def connect(self):
        """Kết nối đến server"""
        self.reader, self.writer = await asyncio.open_connection(
            self.host, self.port
        )
        
        # Hiển thị thông báo kết nối
        self.stdscr.clear()
        self.stdscr.addstr(0, 0, "Connecting to server...")
        self.stdscr.refresh()
        
        await asyncio.sleep(0.5)
    
    async def receive_loop(self):
        """Nhận state từ server và render"""
        try:
            while self.running:
                data = await self.reader.readline()
                if not data:
                    break
                
                msg = json.loads(data.decode())
                
                if msg.get("type") == "state":
                    game_state = msg.get("data", {})
                    self.renderer.render(game_state)
        
        except Exception as e:
            self.show_error(f"Receive error: {e}")
        finally:
            self.running = False
    
    async def input_loop(self):
        """Xử lý input từ người chơi"""
        await self.input_handler.run()
    
    def send_action(self, action):
        """Gửi action lên server"""
        try:
            msg = {
                "type": "input",
                "action": action
            }
            data = (json.dumps(msg) + "\n").encode()
            self.writer.write(data)
        except Exception as e:
            self.show_error(f"Send error: {e}")
    
    def show_error(self, message):
        """Hiển thị lỗi"""
        try:
            max_y, max_x = self.stdscr.getmaxyx()
            self.stdscr.addstr(max_y // 2, 2, message[:max_x-4], curses.color_pair(1))
            self.stdscr.refresh()
        except:
            pass
    
    async def run(self):
        """Chạy game client"""
        try:
            # Khởi tạo renderer
            self.renderer.initialize(self.stdscr)
            # Kết nối server
            await self.connect()
            # Khởi tạo input handler
            self.input_handler = InputHandler(self, self.stdscr)
            
            # Chạy các loops
            await asyncio.gather(
                self.receive_loop(),
                self.input_loop()
            )
            
        except Exception as e:
            self.show_error(f"Fatal error: {e}")
            await asyncio.sleep(2)
        
        finally:
            self.running = False
            if self.writer:
                self.writer.close()
                await self.writer.wait_closed()

def main_curses(stdscr):
    """Entry point cho curses"""
    client = GameClient(SERVER_HOST, SERVER_PORT, stdscr)
    asyncio.run(client.run())

def main():
    """Main entry point"""
    try:
        curses.wrapper(main_curses)
    except KeyboardInterrupt:
        pass
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()