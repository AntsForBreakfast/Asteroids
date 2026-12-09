import pygame


class Timer:
    def __init__(self) -> None:
        self.current_time: float = 0.0
        self.last_time: float = 0.0

    def has_passed(self, time: float) -> bool:
        if self.current_time - self.last_time >= time:
            self.last_time = self.current_time
            return True
        return False

    def update(self, time: float) -> None:
        self.current_time += time


def compute_velocity(direction: pygame.Vector2, speed: int) -> pygame.Vector2:
    """Helper function to calculate velocity once"""
    if direction.magnitude() > 0:
        return direction.normalize() * speed

    return pygame.Vector2()
