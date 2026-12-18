class GameTimer:
    def __init__(self):
        self.elapsed = 0.0
    def update(self,dt):
        self.elapsed += dt
    def reset(self):
        self.elapsed = 0.0
    def formatted(self):
        minutes = int(self.elapsed // 60)
        seconds = int(self.elapsed % 60)
        return f"{minutes:02d} : {seconds:02d}"   
