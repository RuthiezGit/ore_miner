import pygame


class LivesHUD:
    def __init__(self, font, max_lives, text_color, heart_color, x, y=16):
        self.font = font
        self.max_lives = max_lives
        self.text_color = text_color
        self.heart_color = heart_color
        self.x = x
        self.y = y

    def draw_heart(self, screen, center, size, filled=True):
        cx, cy = center
        points = [
            (cx, cy + size * 0.46),
            (cx - size * 0.50, cy + size * 0.02),
            (cx - size * 0.50, cy - size * 0.24),
            (cx - size * 0.34, cy - size * 0.46),
            (cx - size * 0.12, cy - size * 0.46),
            (cx, cy - size * 0.30),
            (cx + size * 0.12, cy - size * 0.46),
            (cx + size * 0.34, cy - size * 0.46),
            (cx + size * 0.50, cy - size * 0.24),
            (cx + size * 0.50, cy + size * 0.02),
        ]
        points = [(round(x), round(y)) for x, y in points]
        if filled:
            pygame.draw.polygon(screen, self.heart_color, points)
        else:
            pygame.draw.polygon(screen, self.heart_color, points, width=2)

    def draw(self, screen, lives):
        label = self.font.render("Lives:", True, self.text_color)
        screen.blit(label, (self.x, self.y))
        start_x = self.x + label.get_width() + 18
        center_y = self.y + label.get_height() // 2

        for i in range(self.max_lives):
            self.draw_heart(
                screen,
                (start_x + i * 28, center_y),
                size=20,
                filled=(i < lives)
            )
