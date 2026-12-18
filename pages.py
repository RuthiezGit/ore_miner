import pygame

# --------------------------------
# WIN AND LOSE SCREENS
# --------------------------------

def _draw_centered_text(surface, text, font, color, center_x, y):
    rendered = font.render(text, True, color)
    rect = rendered.get_rect(center=(center_x, y))
    surface.blit(rendered, rect)


def _draw_end_overlay(
    surface,
    title,
    title_color,
    subtitle,
    score,
    action_hint,
    big_font,
    font,
    small_font,
    text_color=(240, 240, 245),
):
    width, height = surface.get_size()
    center_x = width // 2
    center_y = height // 2

    # Semi-transparent dark backdrop over the final board
    overlay = pygame.Surface((width, height), pygame.SRCALPHA)
    overlay.fill((10, 10, 18, 185))
    surface.blit(overlay, (0, 0))

    # Centered summary card
    card_w, card_h = min(480, width - 80), 230
    card_rect = pygame.Rect(center_x - card_w // 2, center_y - card_h // 2, card_w, card_h)
    pygame.draw.rect(surface, (28, 28, 44), card_rect, border_radius=12)
    pygame.draw.rect(surface, title_color, card_rect, width=2, border_radius=12)

    _draw_centered_text(surface, title, big_font, title_color, center_x, card_rect.top + 48)
    _draw_centered_text(surface, subtitle, small_font, (195, 200, 215), center_x, card_rect.top + 92)
    _draw_centered_text(surface, f"Final Score: {score}", font, text_color, center_x, card_rect.top + 134)
    _draw_centered_text(surface, action_hint, small_font, (170, 220, 255), center_x, card_rect.top + 184)


def draw_win_screen(surface, score, lives_left, big_font, font, small_font, text_color=(240, 240, 245)):
    subtitle = f"All bricks cleared with {lives_left} {'life' if lives_left == 1 else 'lives'} left!"
    _draw_end_overlay(
        surface=surface,
        title="YOU WIN!",
        title_color=(80, 225, 130),
        subtitle=subtitle,
        score=score,
        action_hint="Press R to Play Again  |  ESC to Quit",
        big_font=big_font,
        font=font,
        small_font=small_font,
        text_color=text_color,
    )


def draw_lose_screen(surface, score, bricks_remaining, big_font, font, small_font, text_color=(240, 240, 245)):
    subtitle = f"Out of lives — {bricks_remaining} {'brick' if bricks_remaining == 1 else 'bricks'} remaining"
    _draw_end_overlay(
        surface=surface,
        title="GAME OVER",
        title_color=(245, 85, 75),
        subtitle=subtitle,
        score=score,
        action_hint="Press R to Restart  |  ESC to Quit",
        big_font=big_font,
        font=font,
        small_font=small_font,
        text_color=text_color,
    )


# --------------------------------
# AYESHA: PAUSE AND HOW TO PLAY
# --------------------------------


class GamePages:

    GOLD = (255, 218, 100)
    WHITE = (245, 247, 250)
    MUTED = (205, 215, 225)
    PANEL = (8, 18, 25)

    def __init__(self):
        self.paused = False
        self.show_instructions = False
        self.paused_before_instructions = False
        self.instructions_from_welcome = False

        self.start_button = pygame.Rect(0, 0, 0, 0)
        self.help_button = pygame.Rect(0, 0, 0, 0)
        self.resume_button = pygame.Rect(0, 0, 0, 0)
        self.close_button = pygame.Rect(0, 0, 0, 0)

    def handle_event(self, event, game_state):
        """Return 'start' or 'quit' when the event requests either action."""

        if event.type == pygame.KEYDOWN:
            if self.show_instructions:
                if event.key in (pygame.K_ESCAPE, pygame.K_h):
                    self.close_instructions()
                return None

            if game_state == "WELCOME":
                if event.key == pygame.K_s:
                    return "start"
                if event.key == pygame.K_h:
                    self.open_instructions(from_welcome=True)
                elif event.key == pygame.K_ESCAPE:
                    return "quit"
                return None

            if game_state == "PLAYING":
                if event.key == pygame.K_p:
                    self.paused = not self.paused
                elif event.key == pygame.K_h:
                    self.open_instructions(from_welcome=False)
                elif event.key == pygame.K_ESCAPE and self.paused:
                    self.paused = False
                return None

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos

            if self.show_instructions:
                if self.close_button.collidepoint(mouse_pos):
                    self.close_instructions()
                return None

            if game_state == "WELCOME":
                if self.start_button.collidepoint(mouse_pos):
                    return "start"
                if self.help_button.collidepoint(mouse_pos):
                    self.open_instructions(from_welcome=True)

            elif game_state == "PLAYING" and self.paused:
                if self.resume_button.collidepoint(mouse_pos):
                    self.paused = False

        return None

    def open_instructions(self, from_welcome=False):
        self.instructions_from_welcome = from_welcome
        self.paused_before_instructions = self.paused
        if not from_welcome:
            self.paused = True
        self.show_instructions = True

    def close_instructions(self):
        self.show_instructions = False
        if not self.instructions_from_welcome:
            self.paused = self.paused_before_instructions
        self.instructions_from_welcome = False

    @staticmethod
    def _draw_button(screen, rect, label, font, mouse_pos):
        hovered = rect.collidepoint(mouse_pos)
        fill = (30, 105, 125) if hovered else (15, 65, 83)
        border = (255, 224, 130) if hovered else (80, 190, 205)

        pygame.draw.rect(screen, fill, rect, border_radius=12)
        pygame.draw.rect(screen, border, rect, width=2, border_radius=12)

        label_surface = font.render(label, True, (255, 255, 255))
        screen.blit(label_surface, label_surface.get_rect(center=rect.center))

    def draw_welcome(self, screen, background, miner, title_font, body_font):
        screen.blit(background, (0, 0))

        # Slight dark wash keeps the title and controls readable.
        shade = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        shade.fill((0, 8, 15, 85))
        screen.blit(shade, (0, 0))

        width, height = screen.get_size()
        mouse_pos = pygame.mouse.get_pos()

        # Character on the right, preserving the transparent background.
        target_height = int(height * 0.82)
        scale = target_height / miner.get_height()
        target_width = int(miner.get_width() * scale)
        character = pygame.transform.smoothscale(
            miner, (target_width, target_height)
        )
        character_rect = character.get_rect(
            midbottom=(int(width * 0.78), height - 12)
        )
        screen.blit(character, character_rect)

        title = title_font.render("ORE MINER", True, self.GOLD)
        title_shadow = title_font.render("ORE MINER", True, (15, 25, 28))
        title_rect = title.get_rect(center=(int(width * 0.34), 150))
        screen.blit(title_shadow, title_rect.move(3, 4))
        screen.blit(title, title_rect)

        subtitle = body_font.render(
            "Mine ores. Collect points. Beat the clock.",
            True, self.WHITE
        )
        screen.blit(
            subtitle,
            subtitle.get_rect(center=(int(width * 0.34), 205))
        )

        button_width = min(270, int(width * 0.36))
        button_height = 58
        button_x = int(width * 0.34 - button_width / 2)
        self.start_button = pygame.Rect(
            button_x, 285, button_width, button_height
        )
        self.help_button = pygame.Rect(
            button_x, 365, button_width, button_height
        )

        self._draw_button(
            screen, self.start_button, "START GAME  (S)",
            body_font, mouse_pos
        )
        self._draw_button(
            screen, self.help_button, "HOW TO PLAY  (H)",
            body_font, mouse_pos
        )

        hint = pygame.font.SysFont("arial", 16).render(
            "Use the buttons or keyboard to navigate",
            True, self.MUTED
        )
        screen.blit(
            hint,
            hint.get_rect(center=(int(width * 0.34), 455))
        )

    def draw_pause_overlay(self, screen, title_font, body_font):
        if not self.paused or self.show_instructions:
            return

        width, height = screen.get_size()
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 165))
        screen.blit(overlay, (0, 0))

        panel = pygame.Rect(width // 2 - 190, height // 2 - 105, 380, 210)
        pygame.draw.rect(screen, (13, 28, 38), panel, border_radius=16)
        pygame.draw.rect(screen, (80, 190, 205), panel, 2, border_radius=16)

        title = title_font.render("PAUSED", True, self.GOLD)
        screen.blit(title, title.get_rect(center=(width // 2, height // 2 - 48)))

        self.resume_button = pygame.Rect(width // 2 - 125, height // 2 + 5, 250, 52)
        self._draw_button(
            screen, self.resume_button, "RESUME  (P)",
            body_font, pygame.mouse.get_pos()
        )

        hint = pygame.font.SysFont("arial", 16).render(
            "H - How to Play     ESC - Resume",
            True, self.MUTED
        )
        screen.blit(hint, hint.get_rect(center=(width // 2, height // 2 + 82)))

    def draw_instructions(self, screen, title_font, body_font):
        if not self.show_instructions:
            return

        width, height = screen.get_size()

        # Transparent overlay: the welcome/game scene remains visible beneath it.
        overlay = pygame.Surface((width, height), pygame.SRCALPHA)
        overlay.fill((3, 12, 20, 190))
        screen.blit(overlay, (0, 0))

        panel = pygame.Rect(55, 42, width - 110, height - 84)
        panel_layer = pygame.Surface((panel.width, panel.height), pygame.SRCALPHA)
        pygame.draw.rect(
            panel_layer, (10, 27, 38, 205),
            panel_layer.get_rect(), border_radius=18
        )
        pygame.draw.rect(
            panel_layer, (80, 190, 205, 235),
            panel_layer.get_rect(), width=2, border_radius=18
        )
        screen.blit(panel_layer, panel.topleft)

        title = title_font.render("HOW TO PLAY", True, self.GOLD)
        screen.blit(title, title.get_rect(center=(width // 2, 105)))

        instructions = [
            "Move the miner with A / D or the left and right arrow keys.",
            "Keep the pickaxe bouncing to break the ores.",
            "Different ores give different points and need different hits.",
            "You start with 3 lives and can hold up to 5 lives.",
            "Power-ups may appear when an ore is destroyed (they are collected automatically):",
            "X1 - Slow Motion: reduces pickaxe speed by 35% for 8 seconds.",
            "X2 - Double Points: doubles points earned for 10 seconds.",
            "X3 - Extra Life: immediately adds one life, up to the 5-life limit.",
            "Power-ups are random; a round may have none, and no more than 5 can appear.",
            "S - Start  |  P - Pause / resume  |  H - How to Play",
            "R - Restart after winning or losing  |  ESC - Close / back"
        ]

        line_font = pygame.font.SysFont("arial", 16)
        y = 158
        for line in instructions:
            rendered = line_font.render(line, True, self.WHITE)
            screen.blit(
                rendered,
                rendered.get_rect(center=(width // 2, y))
            )
            y += 29

        self.close_button = pygame.Rect(width // 2 - 125, height - 105, 250, 48)
        self._draw_button(
            screen, self.close_button, "BACK  (H / ESC)",
            body_font, pygame.mouse.get_pos()
        )

