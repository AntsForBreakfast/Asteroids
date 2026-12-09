from random import uniform, choice, randrange

import pygame
from pygame import Vector2, Rect

from entities import Asteroid, Ship, Bullet, TrackingMissile
from utils import compute_velocity, Timer
from settings import (
    DISPLAY_SIZE,
    ASTEROID_MIN_RADIUS,
    ASTEROID_MAX_RADIUS,
    ASTEROID_MIN_SPEED,
    ASTEROID_MAX_SPEED,
    ASTEROID_SPAWN_EDGES,
    ASTEROID_SPAWN_DIRECTION_ANGLE,
    ASTEROID_UNDETECTED_COLOR,
    PLAYER_SHIP_INITIAL_POSITION,
    PLAYER_SHIP_SIZE,
    PLAYER_SHIP_ACCELERATION,
    PLAYER_SHIP_MAXIMUM_ACCELERATION,
    PLAYER_SHIP_HEALTH,
    PLAYER_SHIP_ROTATION_SPEED,
    PLAYER_SHIP_ANGLE,
    PLAYER_SHIP_HIT_RADIUS,
    PLAYER_BULLET_SPEED,
    PLAYER_BULLET_SIZE,
    PLAYER_BULLET_COLOR,
    PLAYER_BULLET_HIT_RADIUS,
    PLAYER_SHIP_SURFACE,
    ALIEN_SHIP_SIZE,
    ALIEN_SHIP_SURFACE,
    ALIEN_SHIP_HIT_RADIUS,
    ALIEN_SHIP_ACCELERATION,
    ALIEN_SHIP_MAXIMUM_ACCELERATION,
    ALIEN_SHIP_HEALTH,
    ALIEN_SHIP_ROTATION_SPEED,
    ALIEN_SHIP_ANGLE,
    ALIEN_INITIAL_FACE_DIRECTION,
    ALIEN_MISSLE_SURFACE,
    ALIEN_MISSLE_ACCELERATION,
    ALIEN_MISSLE_MAX_SPEED,
)


def create_asteroid_fragments(asteroid: Asteroid) -> tuple[Asteroid, Asteroid]:
    asteroid_radius = asteroid.radius // 2

    fragment_one_velocity = asteroid.velocity.rotate(-45)
    fragment_one = Asteroid(
        asteroid.position.copy(),
        fragment_one_velocity,
        asteroid_radius,
        Timer(),
        "orange",
        asteroid_radius
    )

    fragment_two_velocity = asteroid.velocity.rotate(45)
    fragment_two = Asteroid(
        asteroid.position.copy(),
        fragment_two_velocity,
        asteroid_radius,
        Timer(),
        "orange",
        asteroid_radius
    )
    
    return (fragment_one, fragment_two)

def create_asteroid() -> Asteroid:
    def compute_random_inward_direction_at_edge(edge: str) -> Vector2:
        direction = Vector2(1, uniform(-1, 1))
        angle = ASTEROID_SPAWN_DIRECTION_ANGLE[edge]

        return direction.rotate(angle)

    def compute_random_position_at_edge(
        edge: str, outer_bounds: Rect, inner_bounds: Rect
    ) -> Vector2:
        if edge == "left":
            return Vector2(
                uniform(outer_bounds.left, inner_bounds.left),
                uniform(outer_bounds.top, outer_bounds.bottom),
            )

        if edge == "right":
            return Vector2(
                uniform(inner_bounds.right, outer_bounds.right),
                uniform(outer_bounds.top, outer_bounds.bottom),
            )

        if edge == "top":
            return Vector2(
                uniform(outer_bounds.left, outer_bounds.right),
                uniform(outer_bounds.top, inner_bounds.top),
            )

        raise ValueError("Unknown edge")

    asteroid_radius = randrange(ASTEROID_MIN_RADIUS, ASTEROID_MAX_RADIUS)
    spawn_bounds = Rect(
        -asteroid_radius,
        -asteroid_radius,
        DISPLAY_SIZE[0] + asteroid_radius * 2,
        DISPLAY_SIZE[1] + asteroid_radius * 2,
    )
    spawn_edge = choice(ASTEROID_SPAWN_EDGES)
    movement_direction = compute_random_inward_direction_at_edge(spawn_edge)
    speed = randrange(ASTEROID_MIN_SPEED, ASTEROID_MAX_SPEED)
    position = compute_random_position_at_edge(
        spawn_edge, outer_bounds=spawn_bounds, inner_bounds=spawn_bounds
    )

    return Asteroid(
        position,
        compute_velocity(movement_direction, speed),
        asteroid_radius,
        Timer(),
        ASTEROID_UNDETECTED_COLOR,
        hit_radius=asteroid_radius,
    )


def create_player_ship() -> Ship:
    return Ship(
        position=Vector2(PLAYER_SHIP_INITIAL_POSITION),
        size=PLAYER_SHIP_SIZE,
        angle=PLAYER_SHIP_ANGLE,
        rotation_speed=PLAYER_SHIP_ROTATION_SPEED,
        acceleration=PLAYER_SHIP_ACCELERATION,
        max_speed=PLAYER_SHIP_MAXIMUM_ACCELERATION,
        health=PLAYER_SHIP_HEALTH,
        hit_radius=PLAYER_SHIP_HIT_RADIUS,
        surface=PLAYER_SHIP_SURFACE,
    )

def create_alien_ship() -> Ship:
    def compute_random_position_at_edge(
        edge: str, outer_bounds: Rect, inner_bounds: Rect
    ) -> Vector2:
        if edge == "left":
            return Vector2(
                uniform(outer_bounds.left, inner_bounds.left),
                uniform(outer_bounds.top, outer_bounds.bottom),
            )

        if edge == "right":
            return Vector2(
                uniform(inner_bounds.right, outer_bounds.right),
                uniform(outer_bounds.top, outer_bounds.bottom),
            )

        if edge == "top":
            return Vector2(
                uniform(outer_bounds.left, outer_bounds.right),
                uniform(outer_bounds.top, inner_bounds.top),
            )

        raise ValueError("Unknown edge")
    
    spawn_edge = choice(ASTEROID_SPAWN_EDGES)
    spawn_bounds = Rect(
        -ALIEN_SHIP_SURFACE.width, 
        -ALIEN_SHIP_SURFACE.height,
        DISPLAY_SIZE[0] + ALIEN_SHIP_SURFACE.width,
        DISPLAY_SIZE[1] + ALIEN_SHIP_SURFACE.height,
    )
    position = compute_random_position_at_edge(
        spawn_edge, outer_bounds=spawn_bounds, inner_bounds=spawn_bounds
    )

    # Center Surface is 50 but the rect is 25 at the center so the center is
    # half of the surface
    position.x += ALIEN_SHIP_SURFACE.width / 2
    position.y += ALIEN_SHIP_SURFACE.height / 2

    return Ship(
        position=position,
        size=ALIEN_SHIP_SIZE,
        angle=ALIEN_SHIP_ANGLE,
        rotation_speed=ALIEN_SHIP_ROTATION_SPEED,
        acceleration=ALIEN_SHIP_ACCELERATION,
        max_speed=ALIEN_SHIP_MAXIMUM_ACCELERATION,
        health=ALIEN_SHIP_HEALTH,
        hit_radius=ALIEN_SHIP_HIT_RADIUS,
        surface=ALIEN_SHIP_SURFACE,
        face_direction=Vector2(ALIEN_INITIAL_FACE_DIRECTION)
    )

def create_bullet(ship:Ship) -> Bullet:
    return Bullet(
        ship.position.copy(),
        ship.face_direction.elementwise() * PLAYER_BULLET_SPEED,
        PLAYER_BULLET_SIZE,
        PLAYER_BULLET_HIT_RADIUS,
        PLAYER_BULLET_COLOR,
    )

def create_tracking_missile(ship:Ship) -> TrackingMissile:
    position = ship.position.copy()
    position.y -= ship.size[1] /2

    face_direction = ship.position.copy()
    if face_direction.magnitude() != 0:
        face_direction.normalize_ip()

    surface = pygame.transform.rotate(
        ALIEN_MISSLE_SURFACE, ship.angle-PLAYER_SHIP_ANGLE
    )
    return TrackingMissile(
        position,
        ALIEN_MISSLE_ACCELERATION,
        ALIEN_MISSLE_MAX_SPEED,
        face_direction,
        surface,
    )