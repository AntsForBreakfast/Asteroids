import math

import pygame
from pygame import Vector2

from protocols import SpatialEntity
from entities import Ship, Asteroid, Bullet, TrackingMissile
from factory import create_asteroid, create_asteroid_fragments
from utils import Timer
from settings import (
    ASTEROID_DESPAWN_TIME,
    ASTEROID_SPAWN_TIME,
    ASTEROID_FRAGMENTATION_THRESHOLD,
    PLAYER_SHIP_SURFACE,
    ALIEN_SHIP_SURFACE,
    DISPLAY_SIZE,
)


def compute_steering_angle_from_input(
    angle: float, rotation_speed: int, dt: float
) -> float:
    """Calculate the angle from input"""
    keys = pygame.key.get_pressed()

    if keys[pygame.K_a]:
        angle += rotation_speed * dt
    elif keys[pygame.K_d]:
        angle -= rotation_speed * dt

    return angle


def thrust_from_input() -> bool:
    keys = pygame.key.get_pressed()

    if keys[pygame.K_w]:
        return True
    return False


def accelerate_ip(
    velocity: Vector2,
    direction: Vector2,
    acceleration: float,
    dt: float,
) -> None:
    """Applies acceleration to velocity in place"""
    if direction.magnitude() <= 0:
        return

    velocity += acceleration * direction.normalize() * dt


def limit_speed_ip(velocity: Vector2, max_speed: float) -> None:
    """Limits speed to 'max_speed' in place"""
    if velocity.magnitude() < max_speed:
        return

    velocity.update(max_speed * velocity.normalize())


def update_position_ip(
    position: Vector2, velocity: Vector2, dt: float
) -> None:
    """Update position in place"""
    position += velocity * dt


def screen_wrap_entity_ip(entity: SpatialEntity) -> None:
    half_width = entity.size[0] / 2
    half_height = entity.size[1] / 2

    # Entity Right outside Screen Left
    if entity.position.x + half_width <= 0:
        entity.position.x = DISPLAY_SIZE[0] + half_width
    # Entity Left outside Screen Right
    elif entity.position.x - half_width >= DISPLAY_SIZE[0]:
        entity.position.x = -half_width

    # Entity Bottom outside Screen Top
    if entity.position.y + half_height <= 0:
        entity.position.y = DISPLAY_SIZE[1] + half_height
    # Entity Top outside Screen Bottom
    elif entity.position.y - half_height >= DISPLAY_SIZE[1]:
        entity.position.y = -half_height


def is_entity_in_screen_bounds(entity: SpatialEntity) -> bool:
    half_width = entity.size[0] / 2
    half_height = entity.size[1] / 2

    # Entity Right outside Screen Left
    if entity.position.x + half_width <= 0:
        return False
    # Entity Left outside Screen Right
    elif entity.position.x - half_width >= DISPLAY_SIZE[0]:
        return False

    # Entity Bottom outside Screen Top
    if entity.position.y + half_height <= 0:
        return False
    # Entity Top outside Screen Bottom
    elif entity.position.y - half_height >= DISPLAY_SIZE[1]:
        return False

    return True


def update_ship_ip(ship: Ship, dt: float) -> None:
    """Update ship in place"""
    ship.angle = compute_steering_angle_from_input(
        ship.angle, ship.rotation_speed, dt
    )
    ship.surface = pygame.transform.rotate(PLAYER_SHIP_SURFACE, ship.angle)
    ship.thrust = thrust_from_input()
    ship.face_direction.update(
        math.cos(math.radians(ship.angle)), -math.sin(math.radians(ship.angle))
    )

    if ship.thrust:
        accelerate_ip(
            ship.velocity, ship.face_direction, ship.acceleration, dt
        )

    limit_speed_ip(ship.velocity, ship.max_speed)
    update_position_ip(ship.position, ship.velocity, dt)
    screen_wrap_entity_ip(ship)


def update_ship_health_ip(ship: Ship, asteroids: list[Asteroid]) -> None:
    health = ship.health
    for asteroid in asteroids:
        if health <= 0:
            break

        if asteroid.collided_with_ship:
            health -= 1

    ship.health = health


def ship_collision_with_asteroids_ip(
    ship: Ship, asteroids: list[Asteroid]
) -> None:
    for asteroid in asteroids:
        if asteroid.collided_with_bullet:
            continue

        from_ship_to_asteroid = ship.position - asteroid.position
        threshold = ship.hit_radius + asteroid.hit_radius

        if from_ship_to_asteroid.magnitude() <= threshold:
            asteroid.collided_with_ship = True


def update_asteroids_ip(
    asteroids: list[Asteroid], spawn_timer: Timer, dt: float
) -> None:
    remaining_asteroids = []
    for asteroid in asteroids:
        asteroid.despawn_timer.update(dt)

        if asteroid.collided_with_bullet:
            if asteroid.fragments is not None:
                remaining_asteroids.extend(asteroid.fragments)
            continue

        if (
            asteroid.despawn_timer.has_passed(ASTEROID_DESPAWN_TIME)
            or asteroid.collided_with_ship
        ):
            continue

        update_position_ip(asteroid.position, asteroid.velocity, dt)
        remaining_asteroids.append(asteroid)

    asteroids[:] = remaining_asteroids

    if spawn_timer.has_passed(ASTEROID_SPAWN_TIME):
        asteroids.append(create_asteroid())


def bullets_collision_with_asteroids_ip(
    bullets: list[Bullet], asteroids: list[Asteroid]
) -> None:

    for bullet in bullets:
        for asteroid in asteroids:
            if asteroid.collided_with_bullet or asteroid.collided_with_ship:
                continue

            from_bullet_to_asteroid = asteroid.position - bullet.position
            threshold = bullet.hit_radius + asteroid.hit_radius

            if from_bullet_to_asteroid.magnitude() <= threshold:
                asteroid.collided_with_bullet = True
                bullet.collided = True

                if asteroid.radius >= ASTEROID_FRAGMENTATION_THRESHOLD:
                    asteroid.fragments = create_asteroid_fragments(asteroid)

                break


def update_bullets_ip(bullets: list[Bullet], dt: float) -> None:
    active_bullets = []

    for bullet in bullets:
        if bullet.collided or not is_entity_in_screen_bounds(bullet):
            continue

        update_position_ip(bullet.position, bullet.velocity, dt)

        active_bullets.append(bullet)

    bullets[:] = active_bullets


def update_alien_ships_ip(
    player_ship: Ship, alien_ships: list[Ship], dt: float
) -> None:
    def compute_vector_angle(
        vector_a: Vector2, vector_b: Vector2
    ) -> float | None:
        """Angle in degrees"""
        magnitude_a = math.sqrt(vector_a.x**2 + vector_a.y**2)
        magnitude_b = math.sqrt(vector_b.x**2 + vector_b.y**2)

        if magnitude_a == 0 or magnitude_b == 0:
            return

        dot_product = vector_a.x * vector_b.x + vector_a.y * vector_b.y
        angle = math.acos(
            max(-1, min(dot_product / (magnitude_a * magnitude_b), 1))
        )

        return math.degrees(angle)

    def get_rotation_direction(
        current_direction: Vector2, target_direction: Vector2
    ) -> float:
        return (
            current_direction.x * target_direction.y
            - current_direction.y * target_direction.x
        )

    for alien_ship in alien_ships:
        to_player_direction = player_ship.position - alien_ship.position

        if to_player_direction.magnitude() > 0:
            to_player_direction.normalize_ip()

        angle = compute_vector_angle(
            to_player_direction, alien_ship.face_direction
        )
        if angle is not None:
            rotation_direction = get_rotation_direction(
                alien_ship.face_direction, to_player_direction
            )
            if rotation_direction != 0:
                sign = -(rotation_direction / abs(rotation_direction))
            else:
                sign = 1

            alien_ship.angle += angle * sign
            alien_ship.surface = pygame.transform.rotate(
                ALIEN_SHIP_SURFACE, alien_ship.angle
            )
            alien_ship.face_direction = to_player_direction

        accelerate_ip(
            alien_ship.velocity,
            alien_ship.face_direction,
            alien_ship.acceleration,
            dt,
        )
        limit_speed_ip(alien_ship.velocity, alien_ship.max_speed)
        update_position_ip(alien_ship.position, alien_ship.velocity, dt)


# MAKE STEERING FUNCTION FOR ALIEN AND MISSLE, ALMOST SAME AS PLAYER STEERING
def update_tracking_missiles_ip(
    missiles: list[TrackingMissile], 
    targets: list[Ship, Asteroid],
    dt:float
) -> None:
    def find_closest_target(position: Vector2, targets:list[Ship, Asteroid]):
        distance = 0
        _target = None

        for target in targets:
            if target.locked_on:
                continue

            to_target = target.position - position

            if (magnitude:=to_target.magnitude()) > distance:
                distance = magnitude
                _target = target

        if _target is None:
            raise ValueError("Missile cant lock on the target")

        _target.locked_on = True
        return _target


    for missile in missiles:
        if missile.target is None:
            missile.target = find_closest_target(missile.position, targets)
        else:
            to_target = missile.target.position - missile.position
            if to_target.magnitude() != 0:
                to_target.normalize_ip()

            missile.face_direction = to_target

        accelerate_ip(
            missile.velocity,
            missile.face_direction,
            missile.acceleration,
            dt,
        )
        limit_speed_ip(missile.velocity, missile.max_speed)
        update_position_ip(missile.position, missile.velocity, dt)