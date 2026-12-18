import random


class PowerUpManager:
    """Handles power-up probabilities, gameplay effects and effect timers."""

    DROP_CHANCE = 0.20
    MAX_DROPS_PER_ROUND = 5
    MAX_LIVES = 5

    # X3 is deliberately much rarer than the two timed power-ups.
    POWERUP_TYPES = ("x1", "x2", "x3")
    POWERUP_WEIGHTS = (45, 45, 10)

    SLOW_FACTOR = 0.65       # 35% slower
    SLOW_DURATION = 8.0      # seconds
    DOUBLE_DURATION = 10.0   # seconds

    def __init__(self):
        self.reset()

    def reset(self):
        """Start a clean round with no active effects or used drops."""
        self.drops_this_round = 0
        self.slow_remaining = 0.0
        self.double_remaining = 0.0
        self.speed_multiplier = 1.0

    @property
    def score_multiplier(self):
        return 2 if self.double_remaining > 0 else 1

    def try_drop(self, ball_velocity):
        """Roll once per destroyed ore and activate the selected effect."""
        if self.drops_this_round >= self.MAX_DROPS_PER_ROUND:
            return None
        if random.random() >= self.DROP_CHANCE:
            return None

        kind = random.choices(
            self.POWERUP_TYPES,
            weights=self.POWERUP_WEIGHTS,
            k=1
        )[0]
        self.drops_this_round += 1

        if kind == "x1":
            self._set_speed_multiplier(ball_velocity, self.SLOW_FACTOR)
            self.slow_remaining = self.SLOW_DURATION
        elif kind == "x2":
            self.double_remaining = self.DOUBLE_DURATION
        # X3's life is added by control.py, where the current life count is held.
        return kind

    def _set_speed_multiplier(self, ball_velocity, new_multiplier):
        """Change speed without changing the pickaxe's current direction."""
        if self.speed_multiplier != 0:
            ratio = new_multiplier / self.speed_multiplier
            ball_velocity[0] *= ratio
            ball_velocity[1] *= ratio
        self.speed_multiplier = new_multiplier

    def update(self, dt, ball_velocity):
        """Advance timed effects and restore normal speed when X1 expires."""
        if self.slow_remaining > 0:
            self.slow_remaining = max(0.0, self.slow_remaining - dt)
            if self.slow_remaining == 0.0:
                self._set_speed_multiplier(ball_velocity, 1.0)

        if self.double_remaining > 0:
            self.double_remaining = max(0.0, self.double_remaining - dt)
