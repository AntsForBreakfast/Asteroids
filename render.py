import pygame
from pygame import Surface

from entities import Ship, Asteroid, Bullet, TrackingMissile


def ship(screen: Surface, ship: Ship) -> None:
    screen.blit(ship.surface, ship.surface.get_rect(center=ship.position))

def ships(screen: Surface, ships: list[Ship]) -> None:
    for ship in ships:
        screen.blit(ship.surface, ship.surface.get_rect(center=ship.position))

def asteroids(screen: Surface, asteroids: list[Asteroid]) -> None:
    for asteroid in asteroids:
        pygame.draw.circle(
            screen, asteroid.color, asteroid.position, asteroid.radius
        )


def bullets(screen: Surface, bullets: list[Bullet]) -> None:
    for bullet in bullets:
        center = (
            bullet.position.x - bullet.size[0] / 2,
            bullet.position.y - bullet.size[1] / 2,
        )
        pygame.draw.rect(screen, bullet.color, (center, bullet.size), 1)


def tracking_missiles(screen: Surface, missiles: list[TrackingMissile]) -> None:
    for missile in missiles:
        screen.blit(
            missile.surface, missile.surface.get_rect(center=missile.position)
        )

def game_over(screen: Surface, to_render: Surface, position: tuple[int, int]):
    screen.blit(to_render, position)
