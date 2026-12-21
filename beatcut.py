#!/usr/bin/env python3
"""beatcut-srt: find musical hits in an audio/video file and write them as SRT cut markers."""
import argparse
import subprocess
import sys
from pathlib import Path

import numpy as np

RATE = 22050
FRAME = 1024
HOP = 256


def load_audio(path):
    """Decode any file ffmpeg can read to mono float samples."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1",
           "-ar", str(RATE), "-f", "f32le", "-"]
    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    except FileNotFoundError:
        raise RuntimeError("ffmpeg not found. Install it first (macOS: brew install ffmpeg).")
    if result.returncode != 0:
        raise RuntimeError(result.stderr.decode(errors="replace").strip())
    return np.frombuffer(result.stdout, dtype=np.float32)


def onset_strength(samples):
    """Spectral flux: how much energy appears in each frame compared to the last."""
    padded = np.pad(samples, (FRAME // 2, FRAME))
    count = 1 + (len(padded) - FRAME) // HOP
    window = np.hanning(FRAME)
    flux = np.zeros(count)
    previous = None
    for i in range(count):
        frame = padded[i * HOP:i * HOP + FRAME] * window
        spectrum = np.log1p(np.abs(np.fft.rfft(frame)))
        if previous is not None:
            flux[i] = np.maximum(spectrum - previous, 0).sum()
        previous = spectrum
    peak = flux.max()
    return flux / peak if peak > 0 else flux


def find_hits(samples, sensitivity=0.5, min_gap=0.25):
    """Return hit times in seconds. When hits are closer than min_gap, the stronger wins."""
    if len(samples) == 0:
        return []
    flux = onset_strength(samples)
    width = int(0.5 * RATE / HOP) | 1
    average = np.convolve(flux, np.ones(width) / width, mode="same")
    threshold = average + 0.02 + 0.3 * (1 - sensitivity)
    padded = np.pad(flux, 1)
    is_peak = (flux > padded[:-2]) & (flux >= padded[2:]) & (flux > threshold)
    chosen = []
    for i in sorted(np.flatnonzero(is_peak), key=lambda n: -flux[n]):
        if all(abs(i - j) * HOP / RATE >= min_gap for j in chosen):
            chosen.append(i)
    return [float(i * HOP / RATE) for i in sorted(chosen)]


def timestamp(seconds):
    ms = int(round(seconds * 1000))
    return f"{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}"


def to_srt(times, length=0.1, fps=None):
    """Build SRT text. With fps, times snap to the nearest frame."""
    if fps:
        times = sorted({round(t * fps) / fps for t in times})
    blocks = []
    for n, start in enumerate(times, 1):
        end = start + length
        if n < len(times):
            end = min(end, times[n])
        blocks.append(f"{n}\n{timestamp(start)} --> {timestamp(end)}\nCUT {n}\n")
    return "\n".join(blocks)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path, help="audio or video file")
    p.add_argument("-o", "--output", type=Path, help="SRT path (default: next to the input)")
    p.add_argument("-s", "--sensitivity", type=float, default=0.5, help="0 = only strong hits, 1 = more hits (default 0.5)")
    p.add_argument("-g", "--min-gap", type=float, default=0.25, help="minimum seconds between cuts (default 0.25)")
    p.add_argument("-e", "--every", type=int, default=1, help="keep every Nth hit (default 1)")
    p.add_argument("--fps", type=float, help="snap cuts to this frame rate, e.g. 25")
    a = p.parse_args(argv)
    if not 0 <= a.sensitivity <= 1:
        p.error("--sensitivity must be between 0 and 1")
    if a.every < 1 or a.min_gap < 0 or (a.fps is not None and a.fps <= 0):
        p.error("--every must be 1 or more, --min-gap 0 or more, --fps above 0")
    try:
        hits = find_hits(load_audio(a.input), a.sensitivity, a.min_gap)[::a.every]
    except RuntimeError as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    if not hits:
        print("No hits found. Try a higher --sensitivity.", file=sys.stderr)
        return 1
    output = a.output or a.input.with_name(a.input.stem + ".cuts.srt")
    output.write_text(to_srt(hits, fps=a.fps), encoding="utf-8")
    print(f"{len(hits)} cuts -> {output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
