from pathlib import Path
import time
import pygame

BASE_DIR = Path(__file__).resolve().parent
AUDIO_DIR = BASE_DIR / "assets" / "audio"


class AudioManager:
    def __init__(self, music_volume=0.35, sfx_volume=0.75):
        self.music_volume = float(music_volume)
        self.sfx_volume = float(sfx_volume)
        self.muted = False
        self.enabled = False
        self.sounds = {}
        self._last_played = {}

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self.enabled = True
        except pygame.error as exc:
            print(f"[AudioManager] Mixer disabled: {exc}")
            self.enabled = False

    def load_sfx(self, name, filename, volume=None):
        """Load a short sound effect from assets/audio/<filename>."""
        if not self.enabled:
            return None

        path = AUDIO_DIR / filename
        if not path.exists():
            print(f"[AudioManager] Missing sound file: {path}")
            return None

        sound = pygame.mixer.Sound(str(path))
        effective_vol = self.sfx_volume if volume is None else float(volume)
        sound.set_volume(0.0 if self.muted else max(0.0, min(1.0, effective_vol)))
        self.sounds[name] = {
            "sound": sound,
            "base_volume": max(0.0, min(1.0, effective_vol)),
        }
        return sound

    def play_sfx(self, name, cooldown=0.05):
        """Play a loaded sound effect if cooldown (in seconds) has elapsed."""
        if not self.enabled or self.muted:
            return

        entry = self.sounds.get(name)
        if not entry:
            return

        now = time.monotonic()
        last = self._last_played.get(name, 0.0)
        if now - last < cooldown:
            return

        self._last_played[name] = now
        entry["sound"].play()

    def play_music(self, filename="theme.ogg", loops=-1, fade_ms=500):
        """Load and play background music from assets/audio/<filename>."""
        if not self.enabled:
            return

        path = AUDIO_DIR / filename
        if not path.exists():
            print(f"[AudioManager] Missing music file: {path}")
            return

        pygame.mixer.music.load(str(path))
        pygame.mixer.music.set_volume(0.0 if self.muted else self.music_volume)
        pygame.mixer.music.play(loops=loops, fade_ms=fade_ms)

    def stop_music(self, fade_ms=300):
        if not self.enabled:
            return
        if fade_ms > 0:
            pygame.mixer.music.fadeout(fade_ms)
        else:
            pygame.mixer.music.stop()

    def pause_music(self):
        if self.enabled:
            pygame.mixer.music.pause()

    def resume_music(self):
        if self.enabled and not self.muted:
            pygame.mixer.music.unpause()

    def set_music_volume(self, volume):
        self.music_volume = max(0.0, min(1.0, float(volume)))
        if self.enabled and not self.muted:
            pygame.mixer.music.set_volume(self.music_volume)

    def set_sfx_volume(self, volume):
        self.sfx_volume = max(0.0, min(1.0, float(volume)))
        if not self.enabled:
            return
        for entry in self.sounds.values():
            entry["base_volume"] = self.sfx_volume
            entry["sound"].set_volume(0.0 if self.muted else self.sfx_volume)

    def toggle_mute(self):
        """Toggle mute across both music and sound effects."""
        self.muted = not self.muted
        if not self.enabled:
            return self.muted

        pygame.mixer.music.set_volume(0.0 if self.muted else self.music_volume)
        for entry in self.sounds.values():
            entry["sound"].set_volume(0.0 if self.muted else entry["base_volume"])
        return self.muted