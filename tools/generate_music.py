"""
Generate an original, royalty-free ambient piano track for the birthday page.

The track is synthesized from scratch with numpy (no samples, no third-party
music), then encoded to MP3 with LAME. Feel free to tweak the constants and
regenerate:  python tools/generate_music.py
"""

from pathlib import Path

import lameenc
import numpy as np

SR = 44100
BPM = 63.0
BEAT = 60.0 / BPM
BAR = 4.0 * BEAT
DURATION = 136.0
N = int(DURATION * SR)

rng = np.random.default_rng(20250507)
mix = np.zeros(N, dtype=np.float64)


def midi_hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def add(signal: np.ndarray, start: float) -> None:
    """Add a mono signal to the mix at `start` seconds (with clipping)."""
    index = int(start * SR)
    if index >= N:
        return
    if index < 0:
        signal = signal[-index:]
        index = 0
    end = min(N, index + len(signal))
    mix[index:end] += signal[: end - index]


def piano(midi: int, duration: float = 4.6, velocity: float = 0.3) -> np.ndarray:
    """Soft, slightly detuned piano-like tone with a natural decay."""
    n = int(duration * SR)
    t = np.arange(n) / SR
    freq = midi_hz(midi)
    out = np.zeros(n)

    for detune, detune_amp in ((0.0, 1.0), (0.0016, 0.35)):
        detuned = freq * (1.0 + detune)
        for harmonic, amp in enumerate((1.0, 0.42, 0.17, 0.07, 0.03, 0.013), start=1):
            partial = detuned * harmonic * (1.0 + 0.00025 * harmonic * harmonic)
            if partial >= SR / 2.0:
                break
            out += amp * detune_amp * np.sin(
                2.0 * np.pi * partial * t + rng.uniform(0.0, 2.0 * np.pi)
            )

    attack = 0.014
    envelope = np.minimum(t / attack, 1.0) * np.exp(-t / (duration * 0.5))
    envelope *= np.clip((duration - t) / 0.8, 0.0, 1.0)
    return out * envelope * velocity


def pad(notes: list[int], duration: float, velocity: float = 0.1) -> np.ndarray:
    """Warm sustained pad with slow attack and release."""
    n = int(duration * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)

    for midi in notes:
        freq = midi_hz(midi)
        for detune in (-0.0026, 0.0026):
            phase = rng.uniform(0.0, 2.0 * np.pi)
            out += np.sin(2.0 * np.pi * freq * (1.0 + detune) * t + phase)
            out += 0.16 * np.sin(2.0 * np.pi * 2.0 * freq * (1.0 + detune) * t + phase * 0.5)
            out += 0.05 * np.sin(2.0 * np.pi * 3.0 * freq * (1.0 + detune) * t + phase * 1.3)

    attack = 2.1
    release = 2.8
    envelope = np.minimum(t / attack, 1.0) * np.clip((duration - t) / release, 0.0, 1.0)
    envelope *= 1.0 + 0.035 * np.sin(2.0 * np.pi * 0.07 * t)

    return out * envelope * velocity / (len(notes) * 2.0)


def bass(midi: int, duration: float = 5.0, velocity: float = 0.16) -> np.ndarray:
    """Deep, round low note."""
    n = int(duration * SR)
    t = np.arange(n) / SR
    freq = midi_hz(midi)
    out = np.sin(2.0 * np.pi * freq * t) + 0.22 * np.sin(2.0 * np.pi * 2.0 * freq * t)
    envelope = np.minimum(t / 0.03, 1.0) * np.exp(-t / (duration * 0.6))
    envelope *= np.clip((duration - t) / 1.2, 0.0, 1.0)
    return out * envelope * velocity


def bell(midi: int, duration: float = 3.2, velocity: float = 0.09) -> np.ndarray:
    """Airy high sparkle."""
    n = int(duration * SR)
    t = np.arange(n) / SR
    freq = midi_hz(midi)
    out = (
        np.sin(2.0 * np.pi * freq * t)
        + 0.35 * np.sin(2.0 * np.pi * freq * 2.01 * t)
        + 0.12 * np.sin(2.0 * np.pi * freq * 3.02 * t)
    )
    envelope = np.minimum(t / 0.008, 1.0) * np.exp(-t / 1.0)
    envelope *= np.clip((duration - t) / 0.5, 0.0, 1.0)
    return out * envelope * velocity


# ---------------------------------------------------------------------------
# Harmony: Fmaj7 -> Cmaj7 -> G6 -> Am9, two bars per chord
# ---------------------------------------------------------------------------
CHORDS = [
    ([53, 57, 60, 64], 41),
    ([48, 52, 55, 59], 36),
    ([55, 59, 62, 64], 43),
    ([57, 60, 64, 67], 45),
]
SCALE = [69, 72, 74, 76, 79, 81, 84]  # A minor pentatonic, A4..C6

bars = int(np.ceil(DURATION / BAR)) + 1

for bar in range(bars):
    bar_start = bar * BAR
    if bar_start >= DURATION:
        break

    chord_index = (bar // 2) % len(CHORDS)
    notes, root = CHORDS[chord_index]
    section = bar_start / DURATION

    # Pad + bass underneath the whole bar
    add(pad(notes, BAR * 1.05 + 0.6, velocity=0.105), bar_start)
    add(bass(root, duration=5.4, velocity=0.15), bar_start)

    # Sparse arpeggio: three notes per bar
    arp_offsets = (0.0, 1.7, 2.65)
    for step, offset in enumerate(arp_offsets):
        if rng.random() < 0.16:
            continue
        chord_tone = notes[rng.integers(0, len(notes))] + 12
        if rng.random() < 0.3:
            chord_tone += 12
        velocity = 0.2 + 0.14 * rng.random()
        duration = 3.4 + 1.6 * rng.random()
        note_time = bar_start + offset * BEAT
        add(piano(chord_tone, duration=duration, velocity=velocity), note_time)

    # A gentle high melody appears in the second half of the piece
    if section > 0.42 and bar % 2 == 0 and rng.random() < 0.62:
        melody = SCALE[rng.integers(2, len(SCALE))]
        add(piano(melody, duration=5.2, velocity=0.12 + 0.05 * rng.random()),
            bar_start + 2.0 * BEAT)

    # Rare bell shimmer
    if bar % 4 == 3 and rng.random() < 0.5:
        sparkle = SCALE[rng.integers(3, len(SCALE))] + 12
        add(bell(sparkle, velocity=0.055), bar_start + 3.2 * BEAT)


# ---------------------------------------------------------------------------
# Reverb: two decorrelated impulse responses -> wide stereo
# ---------------------------------------------------------------------------
def make_ir(seed: int, seconds: float = 3.2) -> np.ndarray:
    local = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR

    noise = local.standard_normal(n)
    # two moving-average passes = soft, dark reverb tail
    kernel = np.ones(36) / 36.0
    noise = np.convolve(noise, kernel, mode="same")
    noise = np.convolve(noise, kernel, mode="same")

    envelope = np.exp(-t / 0.85)
    attack = int(0.012 * SR)
    envelope[:attack] *= np.linspace(0.0, 1.0, attack)

    ir = noise * envelope
    ir /= np.sqrt(np.sum(ir * ir)) or 1.0
    return ir


def fft_convolve(signal: np.ndarray, impulse: np.ndarray) -> np.ndarray:
    length = len(signal) + len(impulse) - 1
    nfft = 1 << (length - 1).bit_length()
    spectrum = np.fft.rfft(signal, nfft)
    response = np.fft.rfft(impulse, nfft)
    result = np.fft.irfft(spectrum * response, nfft)[: len(signal)]
    return result


print("Rendering reverb...")
ir_left = make_ir(11)
ir_right = make_ir(23)
wet_left = fft_convolve(mix, ir_left)
del ir_left
wet_right = fft_convolve(mix, ir_right)
del ir_right

left = mix * 0.74 + wet_left * 0.5
right = mix * 0.74 + wet_right * 0.5
del wet_left, wet_right

# Fade in / fade out
fade_in = int(3.5 * SR)
fade_out = int(7.0 * SR)
left[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
right[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
left[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
right[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

# Normalize and avoid clipping
peak = max(np.max(np.abs(left)), np.max(np.abs(right))) or 1.0
left = left / peak * 0.86
right = right / peak * 0.86

stereo = np.empty(N * 2, dtype=np.int16)
stereo[0::2] = np.clip(left * 32767.0, -32768, 32767).astype(np.int16)
stereo[1::2] = np.clip(right * 32767.0, -32768, 32767).astype(np.int16)

print("Encoding MP3...")
encoder = lameenc.Encoder()
encoder.set_bit_rate(128)
encoder.set_in_sample_rate(SR)
encoder.set_channels(2)
encoder.set_quality(2)
mp3 = encoder.encode(stereo.tobytes()) + encoder.flush()

output = Path(__file__).resolve().parent.parent / "assets" / "audio" / "background.mp3"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(bytes(mp3))

print(f"OK: {output} ({output.stat().st_size / 1024 / 1024:.2f} MB, {DURATION:.0f} s)")
