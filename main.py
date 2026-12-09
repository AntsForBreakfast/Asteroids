import pygame


import utils
import entities
import factory
import systems
import settings
import render


def main() -> None:
    pygame.init()
    running = True
    clock = pygame.time.Clock()
    screen = pygame.display.set_mode(settings.DISPLAY_SIZE, pygame.SCALED)

    print(screen.get_size())
    print(pygame.display.get_window_size())

    player_ship: entities.Ship = factory.create_player_ship()
    asteroids: list[entities.Asteroid] = [factory.create_asteroid()]
    aliens_ships: list[entities.Ship] = []
    bullets: list[entities.Bullet] = []
    missiles: list[entities.TrackingMissle] = []

    asteroid_spawn_timer = utils.Timer()
    ship_shooting_cooldown_timer = utils.Timer()

    while running:
        dt = clock.tick(settings.FPS) / 1000

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if (
                    event.key == pygame.K_SPACE
                    and ship_shooting_cooldown_timer.has_passed(
                        settings.PLAYER_SHIP_SHOOTING_COOLDOWN
                    )
                ):
                    # bullets.append(factory.create_bullet(player_ship))
                    missiles.append(factory.create_tracking_missile(player_ship))

                if event.key == pygame.K_t:
                    aliens_ships.append(factory.create_alien_ship())

        if player_ship.health:
            ship_shooting_cooldown_timer.update(dt)
            asteroid_spawn_timer.update(dt)
            systems.update_ship_ip(player_ship, dt)
            systems.update_alien_ships_ip(player_ship, aliens_ships, dt)
            systems.update_asteroids_ip(asteroids, asteroid_spawn_timer, dt)
            systems.update_bullets_ip(bullets, dt)
            systems.update_tracking_missiles_ip(
                missiles, [*aliens_ships, *asteroids], dt
            )
            systems.bullets_collision_with_asteroids_ip(bullets, asteroids)
            systems.ship_collision_with_asteroids_ip(player_ship, asteroids)
            systems.update_ship_health_ip(player_ship, asteroids)

        screen.fill(settings.DISPLAY_FILL_COLOR)

        if player_ship.health:
            render.ship(screen, player_ship)
            render.ships(screen, aliens_ships)
            render.asteroids(screen, asteroids)
            render.bullets(screen, bullets)
            render.tracking_missiles(screen, missiles)
            for missile in missiles:
                x, y = int(missile.position.x), int(missile.position.y)

                pygame.draw.line(
                    screen,
                    "purple",
                    (x, y),
                    (x+missile.face_direction.x*50, y + missile.face_direction.y * 50)
                )
        else:
            render.game_over(
                screen, settings.GAME_OVER_SURFACE, settings.GAME_OVER_POSITION
            )

        pygame.display.flip()

        pygame.display.set_caption(
            f"\
            FPS: {int(clock.get_fps())}\
            Asteroids: {len(asteroids)}\
            Bullets: {len(bullets)}\
            "
        )
    pygame.quit()


if __name__ == "__main__":
    main()
