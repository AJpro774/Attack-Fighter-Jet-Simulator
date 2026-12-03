"""Short arcade beeps made in code, so there are no sound files to lose.

If this computer has no speakers (or pygame can't open them), every
play() call does nothing and the game keeps going.

To use your own sounds later, replace the generated buffers with
pygame.mixer.Sound("assets/sounds/shoot.wav").
"""

from __future__ import annotations

import math
import random
import struct

import pygame


class Audio:
    def __init__(self) -> None:
        self.enabled = False
        self.muted = False
        self.sounds: dict[str, pygame.mixer.Sound] = {}
        self.freq = 22050
        self.stereo = False
        try:
            if pygame.mixer.get_init() is None:
                pygame.mixer.init(22050, -16, 1, 512)
            freq, fmt, channels = pygame.mixer.get_init()
            # Generated samples are 16-bit. If the device opened in some
            # other format, skip sound instead of playing garbage.
            if fmt != -16 or channels not in (1, 2) or not freq:
                print("Sound is off (this audio device uses an unexpected format).")
                return
            self.freq = freq
            self.stereo = channels == 2
            pygame.mixer.set_num_channels(16)
            self._build()
            self.enabled = True
        except pygame.error as exc:
            print(f"Sound is off ({exc}). The game will still run.")

    def _build(self) -> None:
        self.sounds = {
            "shoot": self._tone(980, 28, 0.10),
            "missile": self._sweep(720, 280, 90, 0.16),
            "explosion": self._noise(130, 0.28),
            "hit": self._tone(220, 40, 0.14),
            "pickup": self._notes([(660, 40), (880, 70)], 0.16),
            "dry": self._tone(140, 35, 0.10),
            "gameover": self._sweep(520, 120, 200, 0.18),
        }

    def _pack(self, samples: list[float]) -> bytes:
        data = bytearray()
        for sample in samples:
            clipped = max(-32767, min(32767, int(sample)))
            if self.stereo:
                data += struct.pack("<hh", clipped, clipped)
            else:
                data += struct.pack("<h", clipped)
        return bytes(data)

    def _tone(self, frequency: float, ms: int, volume: float) -> pygame.mixer.Sound:
        count = max(1, int(self.freq * ms / 1000))
        samples: list[float] = []
        for i in range(count):
            env = 1 - i / count
            # A soft square wave: chunky, like an old game, and not too harsh.
            wave = 0.6 if math.sin(2 * math.pi * frequency * i / self.freq) >= 0 else -0.6
            samples.append(volume * env * 32767 * wave)
        return pygame.mixer.Sound(buffer=self._pack(samples))

    def _sweep(self, start: float, end: float, ms: int, volume: float) -> pygame.mixer.Sound:
        count = max(1, int(self.freq * ms / 1000))
        samples: list[float] = []
        phase = 0.0
        for i in range(count):
            t = i / count
            freq = start + (end - start) * t
            phase += 2 * math.pi * freq / self.freq
            env = 1 - t
            wave = 0.65 if math.sin(phase) >= 0 else -0.65
            samples.append(volume * env * 32767 * wave)
        return pygame.mixer.Sound(buffer=self._pack(samples))

    def _noise(self, ms: int, volume: float) -> pygame.mixer.Sound:
        rng = random.Random(2)
        count = max(1, int(self.freq * ms / 1000))
        samples = []
        for i in range(count):
            env = (1 - i / count) ** 2
            samples.append(rng.uniform(-1, 1) * volume * env * 32767)
        return pygame.mixer.Sound(buffer=self._pack(samples))

    def _notes(self, notes: list[tuple[float, int]], volume: float) -> pygame.mixer.Sound:
        samples: list[float] = []
        for frequency, ms in notes:
            count = max(1, int(self.freq * ms / 1000))
            for i in range(count):
                env = 1 - i / count
                wave = 0.6 if math.sin(2 * math.pi * frequency * i / self.freq) >= 0 else -0.6
                samples.append(volume * env * 32767 * wave)
        return pygame.mixer.Sound(buffer=self._pack(samples))

    def toggle(self) -> bool:
        """Mute or unmute. Returns True when sound is now muted."""
        self.muted = not self.muted
        return self.muted

    def play(self, name: str) -> None:
        if not self.enabled or self.muted:
            return
        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()
