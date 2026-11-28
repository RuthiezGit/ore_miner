import pygame 
class LivesHUD:
    def __init__(self,font,max_lives,text_color,heart_color,x,y=16):
        self.font = font
        self.max_lives = max_lives
        self.text_color = text_color
        self.heart_color = heart_color
        self.x = x
        self.y = y

    def draw(self,screen,lives):
        label = self.font.render("Lives: " ,True, self.text_color)
        screen.blit(label, (self.x, self.y))
        start_x = self.x + label.get_width() + 18
        center_y = self.y + label.get_height() // 2
        for i in range(self.max_lives):
            center = (start_x + i * 24, center_y)
            if i < lives:
                pygame.draw.circle(screen, self.heart_color, center, 8) #life left
            else:
                pygame.draw.circle(screen, self.heart_color, center,8 ,2) #lost
