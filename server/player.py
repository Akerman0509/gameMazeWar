
from dataclasses import dataclass
from common.enums import Direction

@dataclass
class Player:
    id: str
    x: int
    y: int
    direction: Direction
    score: int
    shoot_cooldown: int

    def serialize(self) -> dict:
        return {
            "id": self.id,
            "x": self.x,
            "y": self.y,
            "dir": self.direction.name,
            "score": self.score,
        }
