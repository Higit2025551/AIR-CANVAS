"""Tiny software synthesizer: every sound is generated with numpy at startup,
so the project needs no audio files."""
import numpy as np
import pygame

SR = 44100

# C major pentatonic over ~2 octaves -> any combination of notes sounds nice.
SCALE_MIDI = [60, 62, 64, 67, 69, 72, 74, 76, 79, 81, 84]
_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]


def note_name(midi: int) -> str:
    return f"{_NAMES[midi % 12]}{midi // 12 - 1}"


def mtof(midi: int) -> float:
    return 440.0 * 2 ** ((midi - 69) / 12)


def _t(dur):
    return np.arange(int(SR * dur)) / SR


def _env(n, attack, decay):
    t = np.arange(n) / SR
    env = np.exp(-t * decay)
    a = int(attack * SR)
    if a > 0:
        env[:a] *= np.linspace(0, 1, a)
    tail = min(n, int(0.03 * SR))
    env[-tail:] *= np.linspace(1, 0, tail)
    return env


#instruments 
def bell(f, dur=1.6):
    t = _t(dur)
    sig = (np.sin(2 * np.pi * f * t)
           + 0.45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 3)
           + 0.2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 6))
    return sig * _env(len(t), 0.002, 2.2)


def flute(f, dur=0.9):
    t = _t(dur)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.5 * t)
    ph = 2 * np.pi * f * np.cumsum(vib) / SR
    sig = np.sin(ph) + 0.3 * np.sin(2 * ph) + 0.1 * np.sin(3 * ph)
    sig += 0.02 * np.random.randn(len(t))  # breath
    return sig * _env(len(t), 0.06, 1.8)


def synth(f, dur=0.7):
    t = _t(dur)
    sig = np.zeros_like(t)
    k = 1
    while k <= 12 and f * k < SR / 2.5:
        sig += np.sin(2 * np.pi * f * k * t) / k ** 1.3
        k += 1
    return sig * _env(len(t), 0.004, 4.0)


def pluck(f, dur=1.3):
    """Karplus-Strong plucked string, vectorised in blocks."""
    n = int(SR * dur)
    p = max(2, int(SR / f))
    y = np.zeros(n)
    y[:p] = np.random.uniform(-1, 1, p)
    i = p
    while i < n:
        j = min(n, i + p - 1)
        y[i:j] = 0.497 * (y[i - p:j - p] + y[i - p + 1:j - p + 1])
        i = j
    return y * _env(n, 0.0, 0.8)


#percussion / ui 
def kick():
    t = _t(0.35)
    freq = 45 + 110 * np.exp(-t * 30)
    return np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 9)


def hat():
    t = _t(0.08)
    noise = np.random.uniform(-1, 1, len(t))
    noise = np.diff(noise, prepend=0)  # crude high-pass
    return noise * np.exp(-t * 60)


def click():
    t = _t(0.06)
    return np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 80)


def whoosh():
    t = _t(0.6)
    noise = np.random.uniform(-1, 1, len(t))
    kernel = np.ones(8) / 8
    noise = np.convolve(noise, kernel, mode="same")
    return noise * np.sin(np.pi * t / t[-1]) ** 2


INSTRUMENTS = [("Bell", bell), ("Flute", flute), ("Synth", synth), ("Harp", pluck)]


def _to_sound(sig, vol=0.6):
    sig = sig / (np.max(np.abs(sig)) + 1e-9) * vol
    pcm = (sig * 32767).astype(np.int16)
    return pygame.sndarray.make_sound(np.ascontiguousarray(np.column_stack([pcm, pcm])))


class Synth:
    def __init__(self):
        pygame.mixer.pre_init(SR, -16, 2, 256)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(48)
        self.bank = [[_to_sound(fn(mtof(m)), 0.5) for m in SCALE_MIDI] for _, fn in INSTRUMENTS]
        self.fx = {
            "kick": _to_sound(kick(), 0.7),
            "hat": _to_sound(hat(), 0.18),
            "click": _to_sound(click(), 0.3),
            "whoosh": _to_sound(whoosh(), 0.35),
        }

    @staticmethod
    def _pan(ch, pan, vol):
        if ch:
            pan = min(1.0, max(0.0, pan))
            ch.set_volume(vol * np.cos(pan * np.pi / 2), vol * np.sin(pan * np.pi / 2))

    def note(self, instrument: int, idx: int, pan=0.5, vol=1.0):
        idx = min(len(SCALE_MIDI) - 1, max(0, idx))
        self._pan(self.bank[instrument][idx].play(), pan, vol)

    def sfx(self, name, vol=1.0):
        ch = self.fx[name].play()
        if ch:
            ch.set_volume(vol)
