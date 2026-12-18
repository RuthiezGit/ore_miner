
import pygame
from pathlib import Path

# Asset directory
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "assets" / "images"
ANIMATION_DIR = IMAGE_DIR / "miner_animation"

class MinerAnimator:
    def __init__(self, frame_size=(250, 200), fps=10):
        self.frame_size = frame_size
        self.fps = fps
        self.animations = {}
        for name in ("idle", "walk_right", "walk_left", "throw"):
            folder = ANIMATION_DIR / name
            frames = []
            for path in sorted(folder.glob("*.png")):
                image = pygame.image.load(str(path)).convert_alpha()
                if name == "walk_left":
                    image = pygame.transform.flip(image, True, False)
                frames.append(image)
            self.animations[name] = frames
        self.state = "idle"
        self.frame_index = 0
        self.frame_timer = 0.0
        self.throwing = False
        self.throw_elapsed = 0.0

    def start_throw(self):
        self.throwing = True
        self.throw_elapsed = 0.0
        self.frame_index = 0
        self.frame_timer = 0.0

    def update(self, dt, moving=False, direction=1):
        if self.throwing:
            self.state = "throw"
            self.throw_elapsed += dt
            frames = self.animations["throw"]
            if not frames:
                self.throwing = False
                self.state = "idle"
                self.frame_index = 0
                return
            self.frame_index = min(int(self.throw_elapsed * self.fps), len(frames)-1)
            if self.throw_elapsed >= len(frames) / self.fps:
                self.throwing = False
                self.frame_index = 0
                self.state = "idle"
            return
        if moving:
            self.state = "walk_right" if direction >= 0 else "walk_left"
        else:
            self.state = "idle"
        frames = self.animations[self.state]
        if not frames:
            self.frame_index = 0
            return
        self.frame_timer += dt
        if self.frame_timer >= 1 / self.fps:
            self.frame_timer = 0.0
            self.frame_index = (self.frame_index + 1) % len(frames)

    def draw(self, screen, paddle):
        frames = self.animations[self.state]
        if not frames:
            return
        frame = frames[self.frame_index % len(frames)]
        rect = frame.get_rect(midbottom=paddle.midbottom)
        screen.blit(frame, rect)


def load_images():
    # Load miner and pickaxe after display initialization
    miner_image = pygame.image.load(
        str(IMAGE_DIR / "miner1.png")
    ).convert_alpha()

    pickaxe_image = pygame.image.load(
        str(IMAGE_DIR / "ore_miner_pickaxe.png")
    ).convert_alpha()

    miner_image = pygame.transform.scale(miner_image, (250, 200))

    # Remove transparent margins, then scale the new pickaxe artwork.
    alpha_bounds = pickaxe_image.get_bounding_rect()
    if not alpha_bounds.width or not alpha_bounds.height:
        raise ValueError("ore_miner_pickaxe.png has no visible artwork.")
    pickaxe_image = pickaxe_image.subsurface(alpha_bounds).copy()
    pickaxe_image = pygame.transform.smoothscale(pickaxe_image, (54, 54))

    return miner_image, pickaxe_image


def load_background(width, height):
    background = pygame.image.load(
        str(IMAGE_DIR / "cave_background1.png")
    ).convert()

    # Resize the background to fit the game window
    background = pygame.transform.smoothscale(
        background, (width, height)
    )

    return background


def draw_background(screen, background):
    screen.blit(background, (0, 0))


def draw_ore(screen, rect, ore_type):
    """
    Draw an ore deposit inside its collision rectangle.
    The rectangle is used for collision detection,
    but is not drawn itself.
    """

    cx, cy = rect.center

    # Different colours for different ore types
    ore_colours = {
        "coal": (65, 68, 75),
        "copper": (190, 105, 55),
        "iron": (175, 180, 190),
        "gold": (255, 205, 45),
        "diamond": (50, 210, 245)
    }

    colour = ore_colours[ore_type]

    # Dark rocky base
    rock_points = [
        (rect.left + 5, cy),
        (rect.left + 13, rect.top + 5),
        (cx - 5, rect.top + 2),
        (rect.right - 10, rect.top + 5),
        (rect.right - 3, cy),
        (rect.right - 12, rect.bottom - 3),
        (rect.left + 12, rect.bottom - 3)
    ]

    pygame.draw.polygon(screen, (55, 48, 65), rock_points)

    # Draw three mineral crystals
    crystal_positions = [
        (cx - 13, cy + 2),
        (cx, cy - 2),
        (cx + 13, cy + 2)
    ]

    for x, y in crystal_positions:

        points = [
            (x, y - 9),
            (x + 6, y - 3),
            (x + 4, y + 7),
            (x - 4, y + 7),
            (x - 6, y - 3)
        ]

        pygame.draw.polygon(screen, colour, points)

        # Lighter highlight on each crystal
        highlight = [
            (x, y - 9),
            (x + 6, y - 3),
            (x, y - 1)
        ]

        pygame.draw.polygon(
            screen,
            (220, 235, 255),
            highlight
        )


def draw_miner(screen, paddle, miner_image):
    miner_rect = miner_image.get_rect(
        midbottom=paddle.midbottom
    )
    screen.blit(miner_image, miner_rect)


def draw_pickaxe(screen, ball_pos, pickaxe_image, angle=0):
    rotated_pickaxe = pygame.transform.rotate(pickaxe_image, angle)
    pickaxe_rect = rotated_pickaxe.get_rect(
        center=(int(ball_pos[0]), int(ball_pos[1]))
    )
    screen.blit(rotated_pickaxe, pickaxe_rect)

def load_miner_animation():
    return MinerAnimator(frame_size=(250, 200), fps=10)


def load_welcome_assets(width, height):
    """Load the welcome-screen cave background and standing miner artwork."""
    background_candidates = (
        IMAGE_DIR / "cave_background2.png",
        IMAGE_DIR / "cave_background2.webp",
        IMAGE_DIR / "cave_background2.jpg",
    )
    miner_candidates = (
        IMAGE_DIR / "miner1.png",
        IMAGE_DIR / "miner1.webp",
        IMAGE_DIR / "miner1(1).webp",
    )

    background_path = next((p for p in background_candidates if p.exists()), None)
    miner_path = next((p for p in miner_candidates if p.exists()), None)

    if background_path is None:
        raise FileNotFoundError(
            "Could not find cave_background2.png or cave_background2.webp "
            "inside assets/images."
        )
    if miner_path is None:
        raise FileNotFoundError(
            "Could not find miner1.png or miner1.webp inside assets/images."
        )

    welcome_background = pygame.image.load(str(background_path)).convert()
    welcome_background = pygame.transform.smoothscale(
        welcome_background, (width, height)
    )

    welcome_miner = pygame.image.load(str(miner_path)).convert_alpha()
    return welcome_background, welcome_miner


class PowerUpRenderer:
    """Loads and draws power-up icons, pop-out animations and timer labels."""

    POPUP_DURATION = 0.85
    POWERUP_TYPES = ("x1", "x2", "x3")

    def __init__(self):
        self.images = {}
        for kind in self.POWERUP_TYPES:
            path = IMAGE_DIR / f"powerup_{kind}.png"
            if not path.exists():
                raise FileNotFoundError(
                    f"Missing power-up image: {path}. Check the filename in assets/images."
                )
            self.images[kind] = pygame.image.load(str(path)).convert_alpha()
        self.reset()

    def reset(self):
        self.popups = []

    def add_popup(self, kind, x, y):
        """Queue the icon animation at the position of the destroyed ore."""
        if kind in self.images:
            self.popups.append({
                "kind": kind, "x": float(x), "y": float(y), "elapsed": 0.0
            })

    def update(self, dt):
        """Advance and remove the short visual pop-out animations."""
        for popup in self.popups[:]:
            popup["elapsed"] += dt
            if popup["elapsed"] >= self.POPUP_DURATION:
                self.popups.remove(popup)

    def draw_popups(self, screen):
        for popup in self.popups:
            progress = min(1.0, popup["elapsed"] / self.POPUP_DURATION)
            size = int(18 + 38 * min(1.0, progress / 0.45))
            alpha = int(255 * (1.0 - progress))
            image = pygame.transform.smoothscale(
                self.images[popup["kind"]], (size, size)
            )
            image.set_alpha(alpha)
            rect = image.get_rect(
                center=(int(popup["x"]), int(popup["y"] - 24 * progress))
            )
            screen.blit(image, rect)

    @staticmethod
    def draw_status(screen, font, screen_width, slow_remaining, double_remaining):
        """Draw countdowns for active timed power-ups below the game timer."""
        entries = []
        if slow_remaining > 0:
            entries.append(("X1 Slow Motion", slow_remaining))
        if double_remaining > 0:
            entries.append(("X2 Double Points", double_remaining))

        for index, (label, remaining) in enumerate(entries):
            text = font.render(
                f"{label}: {remaining:.1f}s", True, (255, 230, 135)
            )
            screen.blit(
                text, (screen_width - text.get_width() - 16, 46 + index * 24)
            )
