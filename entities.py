from dataclasses import dataclass, field

from pygame import Vector2, Surface

from utils import Timer


@dataclass
class Ship:
    position: Vector2
    size: tuple[int, int]
    angle: float
    rotation_speed: int
    acceleration: int
    max_speed: int
    health: int
    hit_radius: int
    surface: Surface
    face_direction: Vector2 = field(default_factory=Vector2)
    velocity: Vector2 = field(default_factory=Vector2)
    thrust: bool = False
    locked_on: bool = False

@dataclass
class Asteroid:
    position: Vector2
    velocity: Vector2
    radius: int
    despawn_timer: Timer
    color: str
    hit_radius: int
    collided_with_ship: bool = False
    collided_with_bullet: bool = False
    fragments: tuple["Asteroid", "Asteroid"] | None = None
    locked_on: bool = False

@dataclass
class Bullet:
    position: Vector2
    velocity: Vector2
    size: tuple[int, int]
    hit_radius: int
    color: tuple[int, int, int]
    collided: bool = False


@dataclass
class TrackingMissile:
    position: Vector2
    acceleration: int
    max_speed: int
    face_direction: Vector2
    surface: Surface
    target: Asteroid|Ship|None = None
    velocity: Vector2 = field(default_factory=Vector2)