import random
import pygame

# Screen dimensions
WIDTH, HEIGHT = 800, 600

# Lives and timer settings
START_LIVES = 3
MAX_LIVES = 5

# Colors (R, G, B)
TEXT_COLOR = (240, 240, 245)

# Paddle settings
PADDLE_WIDTH, PADDLE_HEIGHT = 110, 14
PADDLE_SPEED = 480

# Ball settings
BALL_RADIUS = 8
BALL_SPEED = 264

# Catch point relative to the miner sprite (250 x 200).
# Fine-tune these offsets if the pickaxe does not meet her hand exactly.
HAND_OFFSET_X = 78
HAND_OFFSET_Y = 105
HAND_CATCH_WIDTH = 240
HAND_CATCH_HEIGHT = 60

# Brick grid settings
BRICK_ROWS = 5
BRICK_COLS = 10
BRICK_PADDING = 6
BRICK_TOP_OFFSET = 60
BRICK_WIDTH = (WIDTH - BRICK_PADDING * (BRICK_COLS + 1)) // BRICK_COLS
BRICK_HEIGHT = 30


def create_bricks():
    bricks = []

    ore_types = ["coal", "copper", "iron", "gold", "diamond"]

    ore_hp = {
        "coal": 1,
        "copper": 2,
        "iron": 3,
        "gold": 4,
        "diamond": 5
    }

    ore_score = {
        "coal": 100,
        "copper": 200,
        "iron": 300,
        "gold": 400,
        "diamond": 500
    }

    ore_weights = [35, 25, 20, 12, 8]

    for row in range(BRICK_ROWS):
        for col in range(BRICK_COLS):

            x = BRICK_PADDING + col * (BRICK_WIDTH + BRICK_PADDING)
            y = BRICK_TOP_OFFSET + row * (BRICK_HEIGHT + BRICK_PADDING)

            brick_rect = pygame.Rect(
                x, y, BRICK_WIDTH, BRICK_HEIGHT
            )

            # Randomly select an ore for each brick
            ore_type = random.choices(
                ore_types,
                weights=ore_weights,
                k=1
            )[0]

            bricks.append({
                "rect": brick_rect,
                "type": ore_type,
                "hp": ore_hp[ore_type],
                "max_hp": ore_hp[ore_type],
                "score": ore_score[ore_type]
            })

    return bricks
    
    
    
    
    


def create_floating_score(floating_scores, x, y, points):
    floating_scores.append({
        "text": f"+{points}",
        "x": x,
        "y": y,
        "alpha": 255,
        "timer": 60
    })


def update_floating_scores(floating_scores):
    for item in floating_scores[:]:
        item["y"] -= 0.7
        item["timer"] -= 1
        item["alpha"] = max(0, int(255 * item["timer"] / 60))

        if item["timer"] <= 0:
            floating_scores.remove(item)


def draw_floating_scores(screen, floating_scores, score_font):
    for item in floating_scores:
        text_surface = score_font.render(
            item["text"], True, (255, 255, 255)
        )

        text_surface.set_alpha(item["alpha"])

        screen.blit(
            text_surface,
            (int(item["x"]), int(item["y"]))
        )


def reset_game():
    paddle = pygame.Rect(
        (WIDTH - PADDLE_WIDTH) // 2,
        HEIGHT - 105,
        PADDLE_WIDTH,
        PADDLE_HEIGHT,
    )
    ball_pos = [paddle.centerx + HAND_OFFSET_X, paddle.bottom - HAND_OFFSET_Y]
    ball_vel = [BALL_SPEED * 0.7, -BALL_SPEED]
    bricks = create_bricks()
    score = 0
    # lives = 3
    lives = START_LIVES
    state = "PLAYING"  # PLAYING, GAME_OVER, WIN
    return paddle, ball_pos, ball_vel, bricks, score, lives, state


def draw_centered_text(screen, text, font_obj, y_offset=0):
    surf = font_obj.render(text, True, TEXT_COLOR)
    rect = surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + y_offset))
    screen.blit(surf, rect)

def move_paddle(paddle, keys, dt):
    # Move paddle
    if keys[pygame.K_LEFT] or keys[pygame.K_a]:
        paddle.x -= PADDLE_SPEED * dt
    if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
        paddle.x += PADDLE_SPEED * dt

    # Keep paddle inside screen
    # Let the miner move farther toward the left side of the cave.
    # The wider hand-catch zone compensates for the miner reaching the edge.
    paddle.x = max(0, min(WIDTH - PADDLE_WIDTH, paddle.x))

def move_ball(ball_pos, ball_vel, dt):
    ball_pos[0] += ball_vel[0] * dt
    ball_pos[1] += ball_vel[1] * dt

def check_wall_collision(ball_pos, ball_vel):
    # Left and right walls
    if ball_pos[0] - BALL_RADIUS <= 0:
        ball_pos[0] = BALL_RADIUS
        ball_vel[0] = abs(ball_vel[0])

    elif ball_pos[0] + BALL_RADIUS >= WIDTH:
        ball_pos[0] = WIDTH - BALL_RADIUS
        ball_vel[0] = -abs(ball_vel[0])

    # Top wall
    if ball_pos[1] - BALL_RADIUS <= 0:
        ball_pos[1] = BALL_RADIUS
        ball_vel[1] = abs(ball_vel[1])

def get_hand_catch_rect(paddle):
    hand_x = paddle.centerx + HAND_OFFSET_X
    hand_y = paddle.bottom - HAND_OFFSET_Y
    return pygame.Rect(
        int(hand_x - HAND_CATCH_WIDTH / 2),
        int(hand_y - HAND_CATCH_HEIGHT / 2),
        HAND_CATCH_WIDTH,
        HAND_CATCH_HEIGHT
    )


def check_hand_collision(paddle, ball_pos, ball_vel):
    hand_rect = get_hand_catch_rect(paddle)
    ball_rect = get_ball_rect(ball_pos)

    if ball_vel[1] > 0 and ball_rect.colliderect(hand_rect):
        ball_vel[1] = -abs(ball_vel[1])
        ball_pos[1] = hand_rect.top - BALL_RADIUS
        return True
    return False


def get_ball_rect(ball_pos):
    return pygame.Rect(
        int(ball_pos[0] - BALL_RADIUS),
        int(ball_pos[1] - BALL_RADIUS),
        BALL_RADIUS * 2,
        BALL_RADIUS * 2,
    )


def resolve_ore_collision(previous_ball_pos, ball_pos, ball_vel, ore_rect):
    """Bounce from the side of an ore that the pickaxe actually struck."""
    previous_rect = get_ball_rect(previous_ball_pos)
    current_rect = get_ball_rect(ball_pos)

    # If the pickaxe approached from the left or right, reverse horizontal speed.
    if previous_rect.right <= ore_rect.left:
        ball_pos[0] = ore_rect.left - BALL_RADIUS
        ball_vel[0] = -abs(ball_vel[0])
    elif previous_rect.left >= ore_rect.right:
        ball_pos[0] = ore_rect.right + BALL_RADIUS
        ball_vel[0] = abs(ball_vel[0])
    # Otherwise it approached from above or below, so reverse vertical speed.
    elif previous_rect.bottom <= ore_rect.top:
        ball_pos[1] = ore_rect.top - BALL_RADIUS
        ball_vel[1] = -abs(ball_vel[1])
    elif previous_rect.top >= ore_rect.bottom:
        ball_pos[1] = ore_rect.bottom + BALL_RADIUS
        ball_vel[1] = abs(ball_vel[1])
    else:
        # Fallback for corner/overlap cases where a frame crossed more than one edge.
        overlap_left = current_rect.right - ore_rect.left
        overlap_right = ore_rect.right - current_rect.left
        overlap_top = current_rect.bottom - ore_rect.top
        overlap_bottom = ore_rect.bottom - current_rect.top
        smallest_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

        if smallest_overlap == overlap_left:
            ball_pos[0] = ore_rect.left - BALL_RADIUS
            ball_vel[0] = -abs(ball_vel[0])
        elif smallest_overlap == overlap_right:
            ball_pos[0] = ore_rect.right + BALL_RADIUS
            ball_vel[0] = abs(ball_vel[0])
        elif smallest_overlap == overlap_top:
            ball_pos[1] = ore_rect.top - BALL_RADIUS
            ball_vel[1] = -abs(ball_vel[1])
        else:
            ball_pos[1] = ore_rect.bottom + BALL_RADIUS
            ball_vel[1] = abs(ball_vel[1])

