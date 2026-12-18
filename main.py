import sys
import math
import pygame

from timer import GameTimer
from hud import LivesHUD
from audio_manager import AudioManager
from powerups import PowerUpManager
from pages import GamePages, draw_win_screen, draw_lose_screen
from gui import (
    load_images,
    load_background,
    load_welcome_assets,
    draw_background,
    draw_ore,
    draw_pickaxe,
    load_miner_animation,
    PowerUpRenderer,
)
from control import (
    WIDTH, HEIGHT, START_LIVES, MAX_LIVES, TEXT_COLOR,
    BALL_RADIUS, BALL_SPEED, HAND_OFFSET_X, HAND_OFFSET_Y,
    create_bricks, create_floating_score, update_floating_scores,
    draw_floating_scores, reset_game, move_paddle, move_ball,
    check_wall_collision, get_hand_catch_rect, check_hand_collision,
    get_ball_rect, resolve_ore_collision,
)

# Initialize Pygame
pygame.init()

# Screen dimensions & settings
FPS = 60

# Lives settings
HEART_COLOR = (255, 64, 52)

# Colors (R, G, B)
BG_COLOR = (18, 18, 28)
PADDLE_COLOR = (70, 170, 255)
BALL_COLOR = (255, 255, 255)
BRICK_COLORS = [
    (235, 64, 52),
    (245, 130, 32),
    (245, 200, 32),
    (60, 200, 110),
    (52, 152, 219),
]

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Block Breaker")
clock = pygame.time.Clock()
font = pygame.font.SysFont("arial", 22, bold=True)
big_font = pygame.font.SysFont("arial", 44, bold=True)
small_font = pygame.font.SysFont("arial", 18)
score_font = pygame.font.Font(None, 30)
floating_scores = []


def main():
    # Load the gameplay assets and the separate welcome-screen assets.
    miner_image, pickaxe_image = load_images()
    background = load_background(WIDTH, HEIGHT)
    welcome_background, welcome_miner = load_welcome_assets(WIDTH, HEIGHT)
    miner_anim = load_miner_animation()

    # Initialize background music
    audio = AudioManager(music_volume=0.25)
    audio.play_music("A Mining Song - Original Dwarven Song.mp3")
    music_paused = False

    # Prepare the game but do not begin until the player chooses Start.
    paddle, ball_pos, ball_vel, bricks, score, lives, state = reset_game()
    state = "WELCOME"

    timer = GameTimer()
    pages = GamePages()

    total_hits = 0
    SPEED_INCREASE = 1.10
    HITS_PER_LEVEL = 10
    MAX_SPEED = 650

    hud = LivesHUD(font, MAX_LIVES, TEXT_COLOR, HEART_COLOR, x=WIDTH // 2 - 70)
    powerups = PowerUpManager()
    powerup_renderer = PowerUpRenderer()
    pickaxe_angle = 0.0


    #---------------------------
    # GAME LOOP
    #---------------------------
    while True:
        dt = clock.tick(FPS) / 1000.0
        moving = False
        direction = 1

        # -------------------------
        # Event handling
        # -------------------------
        for event in pygame.event.get():
            if event.type == pygame.QUIT:

                audio.stop_music(fade_ms=0)

                pygame.quit()
                sys.exit()

            action = pages.handle_event(event, state)

            if action == "quit":

                audio.stop_music(fade_ms=0)

                pygame.quit()
                sys.exit()      

            # M toggles music mute
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_m
            ):
                audio.toggle_mute()

            # ESC exits after winning or losing
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_ESCAPE
                and state in ("GAME_OVER", "WIN")
            ):

                audio.stop_music(fade_ms=0)
                
                pygame.quit()
                sys.exit()

            # Start game from welcome screen
            if action == "start" and state == "WELCOME":
                paddle, ball_pos, ball_vel, bricks, score, lives, state = reset_game()
                timer.reset()
                total_hits = 0
                floating_scores.clear()
                powerups.reset()
                powerup_renderer.reset()
                pages.paused = False
                pages.show_instructions = False
                miner_anim.throwing = False
                miner_anim.state = "idle"
                miner_anim.frame_index = 0
                miner_anim.throw_elapsed = 0.0
                pickaxe_angle = 0.0

            # R is only for restarting after a win or loss.
            if (
                event.type == pygame.KEYDOWN
                and event.key == pygame.K_r
                and state in ("GAME_OVER", "WIN")
            ):
                paddle, ball_pos, ball_vel, bricks, score, lives, state = reset_game()
                timer.reset()
                total_hits = 0
                floating_scores.clear()
                powerups.reset()
                powerup_renderer.reset()
                pages.paused = False
                pages.show_instructions = False
                miner_anim.throwing = False
                miner_anim.state = "idle"
                miner_anim.frame_index = 0
                miner_anim.throw_elapsed = 0.0
                pickaxe_angle = 0.0


        # ----------------------------------------------
        # MUSIC PAUSE / RESUME
        # ----------------------------------------------
        should_pause_music = pages.paused or pages.show_instructions

        if should_pause_music and not music_paused:
            audio.pause_music()
            music_paused = True

        elif not should_pause_music and music_paused:
            audio.resume_music()
            music_paused = False

        # -------------------------
        # Gameplay update
        # -------------------------
        if state == "PLAYING" and not pages.paused and not pages.show_instructions:

            timer.update(dt)
            powerups.update(dt, ball_vel)
            keys = pygame.key.get_pressed()

            old_paddle_x = paddle.x
            move_paddle(paddle, keys, dt)
            moving = paddle.x != old_paddle_x
            direction = 1 if paddle.x > old_paddle_x else -1

            previous_ball_pos = ball_pos.copy()
            move_ball(ball_pos, ball_vel, dt)

            # Rotate the pickaxe while flying. This is visual only; it does not
            # control the direction in which the pickaxe travels.

            pickaxe_angle = (pickaxe_angle + 540 * dt) % 360

            check_wall_collision(ball_pos, ball_vel)

            hand_rect = get_hand_catch_rect(paddle)
            missed_hand = (
                ball_vel[1] > 0
                and ball_pos[1] - BALL_RADIUS > hand_rect.bottom
            )

            if missed_hand:
                lives -= 1
                if lives <= 0:
                    state = "GAME_OVER"
                else:
                    ball_pos = [
                        paddle.centerx + HAND_OFFSET_X,
                        paddle.bottom - HAND_OFFSET_Y
                    ]
                    # Preserve an active X1 effect when a new pickaxe is launched.
                    ball_vel = [
                        BALL_SPEED * 0.7 * powerups.speed_multiplier,
                        -BALL_SPEED * powerups.speed_multiplier
                    ]
            else:
                caught = check_hand_collision(paddle, ball_pos, ball_vel)
                if caught:
                    miner_anim.start_throw()

                ball_rect = get_ball_rect(ball_pos)

                for brick in bricks[:]:
                    if ball_rect.colliderect(brick["rect"]):
                        total_hits += 1

                        if total_hits % HITS_PER_LEVEL == 0:
                            current_speed = math.hypot(
                                ball_vel[0], ball_vel[1]
                            )

                            if current_speed > 0:
                                new_speed = min(
                                    current_speed * SPEED_INCREASE,
                                    MAX_SPEED
                                )
                                scale = new_speed / current_speed
                                ball_vel[0] *= scale
                                ball_vel[1] *= scale

                        brick["hp"] -= 1

                        if brick["hp"] <= 0:
                            # Apply the active Double Points effect only to newly earned points.
                            awarded_points = brick["score"] * powerups.score_multiplier
                            score += awarded_points
                            create_floating_score(
                                floating_scores,
                                brick["rect"].centerx,
                                brick["rect"].centery,
                                awarded_points
                            )
                            bricks.remove(brick)

                            # A destroyed ore has a 20% chance to reveal a power-up.
                            # The miner claims it automatically; no extra movement is required.
                            dropped_powerup = powerups.try_drop(ball_vel)
                            if dropped_powerup is not None:
                                powerup_renderer.add_popup(
                                    dropped_powerup,
                                    brick["rect"].centerx,
                                    brick["rect"].centery
                                )
                            if dropped_powerup == "x3":
                                lives = min(MAX_LIVES, lives + 1)

                        resolve_ore_collision(
                            previous_ball_pos,
                            ball_pos,
                            ball_vel,
                            brick["rect"]
                        )
                        break

                if not bricks:
                    state = "WIN"

        # Update floating scores
        if state == "PLAYING" and not pages.paused and not pages.show_instructions:
            update_floating_scores(floating_scores)

        # -------------------------
        # Drawing
        # -------------------------
        if state == "WELCOME":
            pages.draw_welcome(
                screen, welcome_background, welcome_miner,
                big_font, font
            )

        else:
            draw_background(screen, background)

            for brick in bricks:
                draw_ore(screen, brick["rect"], brick["type"])

            draw_floating_scores(screen, floating_scores, score_font)
            powerup_renderer.update(dt)
            powerup_renderer.draw_popups(screen)

            miner_anim.update(
                dt,
                moving=(state == "PLAYING" and moving),
                direction=direction
            )
            miner_anim.draw(screen, paddle)
            draw_pickaxe(screen, ball_pos, pickaxe_image, pickaxe_angle)


            # Score
            score_text = font.render(f"Score: {score}", True, TEXT_COLOR)
            screen.blit(score_text, (16, 16))

            # Lives
            hud.draw(screen, lives)

            # Timer
            time_text = font.render(timer.formatted(), True, TEXT_COLOR)
            screen.blit(
                time_text,
                (WIDTH - time_text.get_width() - 16, 16)
            )

            # Show countdowns for currently active timed power-ups.
            if state == "PLAYING":
                PowerUpRenderer.draw_status(
                    screen, small_font, WIDTH,
                    powerups.slow_remaining, powerups.double_remaining
                )

            # Win and lose screens
            if state == "GAME_OVER":
                draw_lose_screen(
                    screen, score, len(bricks),
                    big_font, font, small_font, TEXT_COLOR
                )
            elif state == "WIN":
                draw_win_screen(
                    screen, score, lives,
                    big_font, font, small_font, TEXT_COLOR
                )
            elif pages.paused:
                pages.draw_pause_overlay(screen, big_font, font)

        # Instructions are drawn last so the underlying scene remains visible.
        if pages.show_instructions:
            pages.draw_instructions(screen, big_font, font)

        pygame.display.flip()


# --------------------------------------------------
# RUN GAME
# --------------------------------------------------
if __name__ == "__main__":
    main()