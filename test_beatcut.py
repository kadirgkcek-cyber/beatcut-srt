import unittest

import numpy as np

from beatcut import RATE, find_hits, timestamp, to_srt


def clicks(times, seconds):
    rng = np.random.default_rng(0)
    audio = rng.normal(0, 0.001, int(seconds * RATE))
    burst = rng.normal(0, 0.5, 2000) * np.exp(-np.arange(2000) / 400)
    for t in times:
        i = int(t * RATE)
        audio[i:i + 2000] += burst
    return audio


class BeatcutTest(unittest.TestCase):
    def test_finds_hits_within_one_25fps_frame(self):
        expected = [0.5 * n for n in range(1, 16)]
        found = find_hits(clicks(expected, 8.5))
        self.assertEqual(len(found), len(expected))
        for a, b in zip(found, expected):
            self.assertLess(abs(a - b), 0.04)

    def test_min_gap(self):
        found = find_hits(clicks([1, 1.5, 2, 2.5, 3], 4), min_gap=0.8)
        self.assertTrue(all(b - a >= 0.8 for a, b in zip(found, found[1:])))

    def test_silence_and_empty(self):
        self.assertEqual(find_hits(np.zeros(RATE)), [])
        self.assertEqual(find_hits(np.zeros(0)), [])

    def test_timestamp(self):
        self.assertEqual(timestamp(3661.5), "01:01:01,500")
        self.assertEqual(timestamp(59.9996), "00:01:00,000")

    def test_srt_snaps_and_never_overlaps(self):
        self.assertEqual(
            to_srt([1.01, 1.06], fps=25),
            "1\n00:00:01,000 --> 00:00:01,040\nCUT 1\n\n"
            "2\n00:00:01,040 --> 00:00:01,140\nCUT 2\n")


if __name__ == "__main__":
    unittest.main()
