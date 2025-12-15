from dataclasses import dataclass, field
from server.player import Player
from server.bullet import Bullet
from server.maze import random_empty_cell, is_wall
from common.enums import Direction, Action
from server.maze import MAZE
from common.constants import SHOOT_COOLDOWN, BULLET_SPEED, DEATH_PENALTY, HIT_SCORE, SHOT_COST, PLAYER_SPEED


def allow_action(player: Player, action: str) -> bool:
    # Placeholder for action validation logic
    return True

@dataclass
class GameState:
    tick: int = 0
    players: dict = field(default_factory=dict)
    bullets: list = field(default_factory=list)
    # Maze là shared, read-only
    maze: list[list[bool]] = field(
        default_factory=lambda: MAZE
    )

    def add_player(self, player_id):
        x, y = random_empty_cell()
        self.players[player_id] = Player(
            id=player_id,
            x=x,
            y=y,
            direction=Direction.UP,
            score=0,
            shoot_cooldown=0
        )

    def remove_player(self, player_id):
        self.players.pop(player_id, None)

    def apply_action(self, player_id, action):
        player = self.players.get(player_id)
        if not player:
            return

        # MOVE / SHOOT logic will go here
        print(f"[INPUT] {player_id} -> {action}")
        player = self.players.get(player_id)
        if not player:
            return
        if action == Action.MOVE_UP.value:
            self._move_player(player, Direction.UP)
                
        elif action == Action.MOVE_DOWN.value:
           self._move_player(player, Direction.DOWN)
        elif action == Action.MOVE_LEFT.value:
            self._move_player(player, Direction.LEFT)
                
        elif action == Action.MOVE_RIGHT.value:
           self._move_player(player, Direction.RIGHT)
        elif action == Action.SHOOT.value:
            self._shoot(player)
            
    def _shoot(self, player):
        if player.shoot_cooldown > 0:
            return
        # Tạo viên đạn mới
        bullet = Bullet (
            x =  player.x,
            y =  player.y,
            direction = player.direction,
            owner_id =  player.id
        )
        self.bullets.append(bullet)
        player.score += SHOT_COST
        player.shoot_cooldown = SHOOT_COOLDOWN
        
    def update_cooldowns(self):
        """Giảm cooldown của tất cả players - gọi mỗi tick"""
        for player in self.players.values():
            if player.shoot_cooldown > 0:
                player.shoot_cooldown -= 1
                
    def update_bullets(self):
        """Cập nhật vị trí bullets mỗi tick"""
        bullets_to_remove = []
        
        for bullet in self.bullets:
            # Bullets di chuyển nhanh hơn players (4x per tick)
            for _ in range(BULLET_SPEED): 
                self.update_cooldowns()
                # Tính vị trí mới
                new_x, new_y = self._get_next_position(
                    bullet.x, bullet.y, bullet.direction
                )
                
                # Kiểm tra va chạm với tường
                if  is_wall(new_x, new_y):
                    bullets_to_remove.append(bullet)
                    continue
                
                # Di chuyển bullet
                bullet.x = new_x
                bullet.y = new_y
                # Kiểm tra va chạm với players
                hit_player = self._check_bullet_hit(bullet)
                if hit_player:
                    self._handle_hit(bullet, hit_player)
                    bullets_to_remove.append(bullet)
                    break
        
        # Xóa bullets đã va chạm
        for bullet in bullets_to_remove:
            if bullet in self.bullets:
                self.bullets.remove(bullet)
                player= self.players.get(bullet.owner_id)
                player.shoot_cooldown= 0
                
        # a = [b.serialize() for b in self.bullets]
        # print (f"[BULLETS] {a}")
                
    def _check_bullet_hit(self, bullet):
        """Kiểm tra bullet có trúng player nào không"""
        for player_id, player in self.players.items():
            # Không thể tự bắn mình
            if player_id == bullet.owner_id:
                continue
            if player.x == bullet.x and player.y == bullet.y:
                return player
        
        return None
                
    def _handle_hit(self, bullet, victim):
        victim.score += DEATH_PENALTY
        shooter = self.players.get(bullet.owner_id)
        if shooter:
            shooter.score += HIT_SCORE
        self._respawn_player(victim)

    def _respawn_player(self, player):
        """Respawn player ở vị trí random"""
        x, y = random_empty_cell()
        player.x = x
        player.y = y
        
        # Random hướng
        import random
        player.direction = random.choice(list(Direction))
        
        # Nếu hướng vào tường, đổi hướng
        next_x, next_y = self._get_next_position(x, y, player.direction)
        if not self.player_can_move_to(next_x, next_y, player.id):
            # Thử các hướng khác
            for direction in Direction:
                next_x, next_y = self._get_next_position(x, y, direction)
                if self.player_can_move_to(next_x, next_y, player.id):
                    player.direction = direction
                    break
            
    def _move_player(self, player, direction):
        if player.direction != direction:
            player.direction = direction
            return
        
        for _step in range(PLAYER_SPEED): # 1 cell per tick
            # Tính vị trí mới
            new_x, new_y = self._get_next_position(player.x, player.y, direction)
            
            # Kiểm tra xem có thể di chuyển không
            if self.player_can_move_to(new_x, new_y, player.id):
                player.x = new_x
                player.y = new_y
            return
            
    def _get_next_position(self, x, y, direction):
        if direction == Direction.UP:
            return x, y - 1
        elif direction == Direction.DOWN:
            return x, y + 1
        elif direction == Direction.LEFT:
            return x - 1, y
        elif direction == Direction.RIGHT:
            return x + 1, y
        return x, y
    
    def player_can_move_to(self, x, y, player_id):
        if is_wall(x, y):
            return False
        
        # Kiểm tra collision với player khác
        for pid, p in self.players.items():
            if pid != player_id and p.x == x and p.y == y:
                return False
        return True
            
    def serialize(self):
        return {
            "tick": self.tick,
            "players": {
                pid: p.serialize()
                for pid, p in self.players.items()
            },
            "bullets": [b.serialize() for b in self.bullets],
            "maze": self.maze
        }
