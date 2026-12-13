"""Generate three synthetic CW timing fixtures. Python 3.9+, standard library only."""
from pathlib import Path
from math import pi, cos, sin
from struct import pack, iter_unpack
from itertools import groupby
import csv
import wave

ROOT = Path(__file__).resolve().parent
SR, FREQ, DOT = 16000, 625, 60
MS = SR // 1000
CODE = {"C": "-.-.", "Q": "--.-", "T": "-", "E": ".", "S": "..."}
CASES = {"standard": 420, "short": 330, "joined": 240}


def plan(gap):
    yield "lead", "", 180
    for i, ch in enumerate("CQTEST"):
        if i:
            yield ("word", "Q to T", gap) if i == 2 else ("letter", "", 3 * DOT)
        for j, char in enumerate(CODE[ch]):
            if j:
                yield "element", "", DOT
            yield ("dot", ch, DOT) if char == "." else ("dash", ch, 3 * DOT)
    yield "tail", "", 180


def pcm(label, duration):
    n = duration * MS
    if label not in {"dot", "dash"}:
        return bytes(2 * n)
    edge = 4 * MS
    out = bytearray()
    for i in range(n):
        x = min(1, i / edge, (n - 1 - i) / edge)
        ramp = 0.5 - 0.5 * cos(pi * x)
        out += pack("<h", round(12000 * ramp * sin(2 * pi * FREQ * i / SR)))
    return bytes(out)


def make():
    with (ROOT / "events.csv").open("w", newline="", encoding="utf8") as table:
        w = csv.writer(table, lineterminator="\n")
        w.writerow(["file", "event", "text", "begin_ms", "end_ms", "duration_ms"])
        for name, gap in CASES.items():
            ms = 0
            with wave.open(str(ROOT / (name + ".wav")), "wb") as f:
                f.setparams((1, 2, SR, 0, "NONE", "not compressed"))
                for kind, text, duration in plan(gap):
                    f.writeframesraw(pcm(kind, duration))
                    w.writerow([name + ".wav", kind, text, ms, ms + duration, duration])
                    ms += duration


def load(name):
    with wave.open(str(ROOT / (name + ".wav")), "rb") as f:
        assert (f.getframerate(), f.getsampwidth(), f.getnchannels()) == (SR, 2, 1)
        return f.readframes(f.getnframes())


def verify():
    # Read the actual signal back as bins of 1 ms, independent of the annotation table.
    # A low nonzero threshold catches even the 1 ms blocks in the edge tapers.
    canonical = load("standard")
    for name, gap in CASES.items():
        data = load(name)
        active = (max(abs(v) for v, in iter_unpack("<h", data[i:i+MS*2])) > 100
                  for i in range(0, len(data), 2 * MS))
        runs = [(level, sum(1 for _ in group)) for level, group in groupby(active)]
        marks = [length for level, length in runs if level]
        spaces = [length for level, length in runs[1:-1] if not level]
        assert marks == [180, 60, 180, 60, 180, 180, 60, 180, 180, 60, 60, 60, 60, 180]
        assert spaces == [60, 60, 60, 180, 60, 60, 60, gap, 180, 180, 60, 60, 180]
        pause_start = sum(n for _, n in runs[:16])
        a = pause_start * MS * 2
        assert data[:a] == canonical[:a]
        assert data[a:a + gap * MS * 2] == bytes(gap * MS * 2)
        assert data[a + gap * MS * 2:] == canonical[a + 420 * MS * 2:]
        print(f"{name:8s} Q ends at {pause_start} ms, next T begins at {pause_start + gap} ms. Gap = {gap} ms.")


if __name__ == "__main__":
    make()
    verify()
