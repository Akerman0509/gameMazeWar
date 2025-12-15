from common.enums import Direction
from dataclasses import dataclass


@dataclass
class Bullet:
    owner_id: str
    x: int
    y: int
    direction: Direction

    def serialize(self) -> dict:
        return {
            "owner": self.owner_id,
            "x": self.x,
            "y": self.y,
            "dir": self.direction.name,
        }
