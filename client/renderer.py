import curses
from common.constants import MAZE_WIDTH, MAZE_HEIGHT
from server.maze import is_wall

class Renderer:
    def __init__(self):
        self.stdscr = None
        self.game_win = None
        self.info_win = None
        self.score_win = None
        
    def initialize(self, stdscr):
        """Khởi tạo curses windows"""
        self.stdscr = stdscr
        
        # Tắt cursor
        curses.curs_set(0)
        
        # Không chờ input
        self.stdscr.nodelay(True)
        
        # Cho phép sử dụng màu
        curses.start_color()
        curses.use_default_colors()
        
        # Định nghĩa color pairs
        curses.init_pair(1, curses.COLOR_RED, -1)      # Walls
        curses.init_pair(2, curses.COLOR_GREEN, -1)    # Players
        curses.init_pair(3, curses.COLOR_YELLOW, -1)   # Bullets
        curses.init_pair(4, curses.COLOR_CYAN, -1)     # UI elements
        curses.init_pair(5, curses.COLOR_WHITE, -1)    # Default
        
        # Tạo các windows
        self._create_windows()
    
    def _create_windows(self):
        """Tạo các sub-windows cho game"""
        max_y, max_x = self.stdscr.getmaxyx()
        
        # Game window (maze area)
        game_height = MAZE_HEIGHT + 2  # +2 cho borders
        game_width = MAZE_WIDTH + 2    # +2 cho borders
        self.game_win = curses.newwin(game_height, game_width, 2, 2)
        self.game_win.box()
        
        # Info window (header)
        self.info_win = curses.newwin(2, game_width, 0, 2)
        
        # Score window (bảng điểm)
        score_start_y = game_height + 3
        score_height = max_y - score_start_y - 1
        self.score_win = curses.newwin(score_height, game_width, score_start_y, 2)
        self.score_win.box()
    
    def render(self, game_state):
        """Render toàn bộ game state"""
        if not self.stdscr:
            return
        
        try:
            maze = game_state.get("maze", [])
            players = game_state.get("players", {})
            bullets = game_state.get("bullets", [])
            tick = game_state.get("tick", 0)
            
            # Clear windows
            self.info_win.erase()
            self.game_win.erase()
            self.score_win.erase()
            
            # Render từng phần
            self._render_header(tick)
            self._render_game(maze, players, bullets)
            self._render_scoreboard(players)
            self._render_controls()
            
            # Refresh tất cả windows
            self.info_win.noutrefresh()
            self.game_win.noutrefresh()
            self.score_win.noutrefresh()
            self.stdscr.noutrefresh()

            curses.doupdate()
            
        except curses.error:
            # Ignore curses errors (e.g., window too small)
            pass
    
    def _render_header(self, tick):
        """Render header với thông tin game"""
        try:
            self.info_win.addstr(0, 2, "╔══ MAZE WAR ══╗", curses.color_pair(4) | curses.A_BOLD)
            self.info_win.addstr(1, 2, f"Tick: {tick:06d}", curses.color_pair(5))
        except curses.error:
            pass
    
    def _render_game(self, maze, players, bullets):
        """Render game grid"""
        # Vẽ border
        self.game_win.box()
        
        for y in range(MAZE_HEIGHT):
            for x in range(MAZE_WIDTH):
                char, color = self._get_cell_display(x, y, maze, players, bullets)
                
                try:
                    # +1 vì border của box
                    self.game_win.addch(y + 1, x + 1, char, color)
                except curses.error:
                    # Bỏ qua nếu vị trí không hợp lệ
                    pass
    
    def _get_cell_display(self, x, y, maze, players, bullets):
        """Xác định ký tự và màu cho cell (x, y)"""
        
        # Kiểm tra bullets trước (hiển thị trên cùng)
        for bullet in bullets:
            
            if bullet.get("x") == x and bullet.get("y") == y:
                char = self._bullet_char(bullet.get("dir"))
                return char, curses.color_pair(3) | curses.A_BOLD
        
        # Kiểm tra players
        for player_id, player in players.items():
            if player.get("x") == x and player.get("y") == y:
                char = self._player_char(player.get("dir"))
                return char, curses.color_pair(2) | curses.A_BOLD
        
        # Kiểm tra wall
        if y < len(maze) and x < len(maze[0]):
            if maze[y][x]:
                char = self.get_wall_char(x, y, maze)
                return char, curses.color_pair(1)
        # Ô trống
        return ' ', curses.color_pair(5)
    
    
    # ╣ ║  ╝ ╗  ╚  ╔ ╩ ╦ ╠ ═ ╬
    def get_wall_char(self, x, y, maze):
        """Xác định ký tự wall dựa trên các wall xung quanh"""
        up = is_wall(x, y - 1)
        down = is_wall(x, y + 1)
        left = is_wall(x - 1, y)
        right = is_wall(x + 1, y)

        if up and down and left and right:
            return '╬'
        elif up and down and left:
            return '╣'
        elif up and down and right:
            return '╠'
        elif left and right and up:
            return '╩'
        elif left and right and down:
            return '╦'
        elif up and down:
            return '║'
        elif left and right:
            return '═'
        elif down and right:
            return '╔'
        elif down and left:
            return '╗'
        elif up and right:
            return '╚'
        elif up and left:
            return '╝'
        elif up:
            return '╨'
        elif down:
            return '╥'
        elif left:
            return '╡'
        elif right:
            return '╞'
        else:
            return '■'
    
    def _player_char(self, direction):
        """Ký tự hiển thị cho player"""
        chars = {
            "UP": "▲",
            "DOWN": "▼",
            "LEFT": "◄",
            "RIGHT": "►"
        }
        return chars.get(direction, "●")
    
    def _bullet_char(self, direction):
        """Ký tự hiển thị cho bullet"""
        chars = {
            "UP": "↑",
            "DOWN": "↓",
            "LEFT": "←",
            "RIGHT": "→"
        }
        return chars.get(direction, "•")
    
    def _render_scoreboard(self, players):
        """Render bảng điểm"""
        try:
            self.score_win.box()
            self.score_win.addstr(0, 2, "[ SCOREBOARD ]", curses.color_pair(4) | curses.A_BOLD)
            
            # Sắp xếp players theo điểm
            sorted_players = sorted(
                players.items(),
                key=lambda x: x[1].get("score", 0),
                reverse=True
            )
            
            row = 1
            for idx, (player_id, player) in enumerate(sorted_players[:10]):  # Top 10
                score = player.get("score", 0)
                color = curses.color_pair(2) if idx == 0 else curses.color_pair(5)
                
                # Hiển thị huy chương cho top 3
                medal = ""
                if idx == 0:
                    medal = "🥇 "
                elif idx == 1:
                    medal = "🥈 "
                elif idx == 2:
                    medal = "🥉 "
                
                text = f"  {medal}{player_id}: {score:>5} pts"
                self.score_win.addstr(row, 1, text[:MAZE_WIDTH], color)
                row += 1
                
        except curses.error:
            pass
    
    def _render_controls(self):
        """Render hướng dẫn điều khiển"""
        try:
            max_y, max_x = self.stdscr.getmaxyx()
            controls = "Controls: ↑↓←→ = Move | SPACE = Shoot | Q = Quit"
            
            self.stdscr.addstr(
                max_y - 1, 
                2, 
                controls[:max_x-4], 
                curses.color_pair(4)
            )
        except curses.error:
            pass
    
