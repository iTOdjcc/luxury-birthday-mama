"""
Generate an original instrumental arrangement of the public-domain
"Happy Birthday" melody for the website.

No samples / no third-party recordings: everything is synthesized with
numpy and encoded with LAME. Regenerate with:
    python tools/generate_happy_birthday.py
"""

from pathlib import Path

import lameenc
import numpy as np

SR = 44100
BPM = 72.0
BEAT = 60.0 / BPM
DURATION = 60.0
N = int(DURATION * SR)

rng = np.random.default_rng(1804)
mix = np.zeros(N, dtype=np.float64)


def midi_hz(midi: int) -> float:
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def add(signal: np.ndarray, start_beat: float) -> None:
    index = int(start_beat * BEAT * SR)
    if index >= N:
        return
    if index < 0:
        signal = signal[-index:]
        index = 0
    end = min(N, index + len(signal))
    mix[index:end] += signal[: end - index]


def piano(midi: int, duration: float = 2.6, velocity: float = 0.3) -> np.ndarray:
    n = int(duration * SR)
    t = np.arange(n) / SR
    freq = midi_hz(midi)
    out = np.zeros(n)

    for detune, detune_amp in ((0.0, 1.0), (0.0015, 0.3)):
        f = freq * (1.0 + detune)
        for harmonic, amp in enumerate((1.0, 0.38, 0.15, 0.06, 0.025), start=1):
            partial = f * harmonic * (1.0 + 0.00022 * harmonic * harmonic)
            if partial >= SR / 2.0:
                break
            out += amp * detune_amp * np.sin(
                2.0 * np.pi * partial * t + rng.uniform(0.0, 2.0 * np.pi)
            )

    attack = 0.012
    envelope = np.minimum(t / attack, 1.0) * np.exp(-t / (duration * 0.55))
    envelope *= np.clip((duration - t) / 0.5, 0.0, 1.0)
    return out * envelope * velocity


def bell(midi: int, duration: float = 3.4, velocity: float = 0.08) -> np.ndarray:
    n = int(duration * SR)
    t = np.arange(n) / SR
    freq = midi_hz(midi)
    out = (
        np.sin(2.0 * np.pi * freq * t)
        + 0.3 * np.sin(2.0 * np.pi * freq * 2.01 * t)
        + 0.1 * np.sin(2.0 * np.pi * freq * 3.02 * t)
    )
    envelope = np.minimum(t / 0.008, 1.0) * np.exp(-t / 1.35)
    envelope *= np.clip((duration - t) / 0.6, 0.0, 1.0)
    return out * envelope * velocity


def pad(notes: list[int], duration: float, velocity: float = 0.075) -> np.ndarray:
    n = int(duration * SR)
    t = np.arange(n) / SR
    out = np.zeros(n)

    for midi in notes:
        freq = midi_hz(midi)
        for detune in (-0.0024, 0.0024):
            phase = rng.uniform(0.0, 2.0 * np.pi)
            out += np.sin(2.0 * np.pi * freq * (1.0 + detune) * t + phase)
            out += 0.15 * np.sin(2.0 * np.pi * 2.0 * freq * (1.0 + detune) * t + phase * 0.6)

    attack = 0.9
    release = 1.4
    envelope = np.minimum(t / attack, 1.0) * np.clip((duration - t) / release, 0.0, 1.0)
    return out * envelope * velocity / (len(notes) * 2.0)


def bass(midi: int, duration: float = 2.4, velocity: float = 0.13) -> np.ndarray:
    n = int(duration * SR)
    t = np.arange(n) / SR
    freq = midi_hz(midi)
    out = np.sin(2.0 * np.pi * freq * t) + 0.2 * np.sin(2.0 * np.pi * 2.0 * freq * t)
    envelope = np.minimum(t / 0.02, 1.0) * np.exp(-t / (duration * 0.7))
    envelope *= np.clip((duration - t) / 0.8, 0.0, 1.0)
    return out * envelope * velocity


# Happy Birthday melody (C major): (midi, length in beats)
MELODY = [
    (60, 0.5), (60, 0.5), (62, 1.0), (60, 1.0), (65, 1.0), (64, 2.0),
    (60, 0.5), (60, 0.5), (62, 1.0), (60, 1.0), (67, 1.0), (65, 2.0),
    (60, 0.5), (60, 0.5), (72, 1.0), (69, 1.0), (65, 1.0), (64, 1.0), (62, 2.0),
    (70, 0.5), (70, 0.5), (69, 1.0), (65, 1.0), (67, 1.0), (65, 2.0),
]

CHORDS = {
    "F": ([53, 57, 60, 65], 41),
    "C7": ([48, 52, 55, 58], 36),
    "Bb": ([46, 50, 53, 58], 34),
}

# (start beat, chord) — accompaniment changes roughly every two beats
SLOTS = [
    (0.0, "F"), (2.0, "C7"), (4.0, "F"),
    (6.0, "F"), (8.0, "C7"), (10.0, "F"),
    (12.0, "F"), (14.0, "Bb"), (16.0, "C7"), (18.0, "F"),
    (19.0, "Bb"), (21.0, "F"), (23.0, "F"),
]

MELODY_LEN = sum(length for _, length in MELODY)

PASS_1_START = 4.0
PASS_2_START = PASS_1_START + MELODY_LEN + 2.0
END_BEAT = PASS_2_START + MELODY_LEN


def schedule_accompaniment(start_beat: float, transpose_slots: bool = False) -> None:
    for index, (offset, chord) in enumerate(SLOTS):
        next_offset = SLOTS[index + 1][0] if index + 1 < len(SLOTS) else MELODY_LEN
        length_beats = max(1.0, next_offset - offset)
        notes, root = CHORDS[chord]
        begin = start_beat + offset

        add(pad(notes, length_beats * BEAT + 1.0, velocity=0.082), begin)
        add(bass(root, duration=length_beats * BEAT + 0.7, velocity=0.135), begin)

        # soft broken chord
        for step in range(0, int(length_beats * 2)):
            note = notes[(step + index) % len(notes)] + 12
            add(piano(note, duration=1.8, velocity=0.07), begin + step * 0.5)


# Intro: airy pad over F
add(pad(CHORDS["F"][0] + [12], 5.0, velocity=0.1), 0.0)
add(bass(CHORDS["F"][1], duration=3.0, velocity=0.1), 0.0)
for step, note in enumerate((53, 57, 60, 65)):
    add(piano(note + 12, duration=2.4, velocity=0.09), step * 0.5)

# Pass 1: melody on piano
for start, chord in ((PASS_1_START, None),):
    schedule_accompaniment(start)

position = PASS_1_START
for midi, length in MELODY:
    add(piano(midi, duration=length * BEAT + 1.8, velocity=0.33), position)
    add(bell(midi + 12, duration=2.6, velocity=0.025), position)
    position += length

# Interlude
add(pad(CHORDS["C7"][0] + [12], 2.8, velocity=0.085), PASS_1_START + MELODY_LEN)
add(bass(CHORDS["C7"][1], duration=2.4, velocity=0.12), PASS_1_START + MELODY_LEN)

# Pass 2: fuller, with bells an octave above
schedule_accompaniment(PASS_2_START)

position = PASS_2_START
for midi, length in MELODY:
    add(piano(midi, duration=length * BEAT + 1.9, velocity=0.3), position)
    add(piano(midi - 12, duration=length * BEAT + 1.4, velocity=0.08), position)
    add(bell(midi + 12, duration=3.6, velocity=0.06), position)
    position += length

# Final chord + long ring
add(pad(CHORDS["F"][0] + [12, 17], 8.0, velocity=0.11), END_BEAT)
add(bass(CHORDS["F"][1], duration=5.0, velocity=0.15), END_BEAT)
for step, note in enumerate((53, 57, 60, 65, 69)):
    add(piano(note, duration=5.5, velocity=0.1 + 0.02 * step), END_BEAT + step * 0.4)


# ---------------------------------------------------------------------------
# Reverb and mastering
# ---------------------------------------------------------------------------
def make_ir(seed: int, seconds: float = 2.8) -> np.ndarray:
    local = np.random.default_rng(seed)
    n = int(seconds * SR)
    t = np.arange(n) / SR

    noise = local.standard_normal(n)
    kernel = np.ones(32) / 32.0
    noise = np.convolve(noise, kernel, mode="same")
    noise = np.convolve(noise, kernel, mode="same")

    envelope = np.exp(-t / 0.75)
    attack = int(0.01 * SR)
    envelope[:attack] *= np.linspace(0.0, 1.0, attack)

    ir = noise * envelope
    ir /= np.sqrt(np.sum(ir * ir)) or 1.0
    return ir


def fft_convolve(signal: np.ndarray, impulse: np.ndarray) -> np.ndarray:
    length = len(signal) + len(impulse) - 1
    nfft = 1 << (length - 1).bit_length()
    spectrum = np.fft.rfft(signal, nfft)
    response = np.fft.rfft(impulse, nfft)
    return np.fft.irfft(spectrum * response, nfft)[: len(signal)]


print("Rendering reverb...")
wet_left = fft_convolve(mix, make_ir(31))
wet_right = fft_convolve(mix, make_ir(47))

left = mix * 0.78 + wet_left * 0.42
right = mix * 0.78 + wet_right * 0.42

fade_in = int(2.0 * SR)
fade_out = int(4.0 * SR)
left[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
right[:fade_in] *= np.linspace(0.0, 1.0, fade_in)
left[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)
right[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)

peak = max(np.max(np.abs(left)), np.max(np.abs(right))) or 1.0
left = left / peak * 0.88
right = right / peak * 0.88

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

output = Path(__file__).resolve().parent.parent / "assets" / "audio" / "happy-birthday.mp3"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_bytes(bytes(mp3))

print(f"OK: {output} ({output.stat().st_size / 1024 / 1024:.2f} MB, {DURATION:.0f} s)")
