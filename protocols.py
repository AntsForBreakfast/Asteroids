from typing import Protocol

from pygame import Vector2


class SpatialEntity(Protocol):
    position: Vector2
    size: tuple[int, int]
