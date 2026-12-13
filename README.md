# Three Morse recordings, one changing gap

Can a decoder print the right words even when a sender consistently rushes the word space? These three synthetic WAVs let you test that distinction. Listen to the silence between the Q and the first T of `CQ TEST`. All fourteen tone bursts are identical across the files.

| Recording | End of Q | Start of T | Word space | Dot units |
| --- | ---: | ---: | ---: | ---: |
| [standard.wav](standard.wav) | 1800 ms | 2220 ms | 420 ms | 7 |
| [short.wav](short.wav) | 1800 ms | 2130 ms | 330 ms | 5.5 |
| [joined.wav](joined.wav) | 1800 ms | 2040 ms | 240 ms | 4 |

The tone is 625 Hz at 20 WPM, with a 60 ms dot and normal spacing. A [standard inter-word gap](https://www.itu.int/rec/R-REC-M.1677-1-200910-I/en) lasts seven dots. A decoder using a five-dot decision boundary can return the same two words for the first two files despite a 90 ms timing difference. Different decoders may use adaptive thresholds.

## Try the comparison

1. Play the files into your preferred local practice decoder at the same level. Write down the output for each file.
2. Open the three waveforms in an audio editor. Compare the same stretch between Q and T, or check [events.csv](events.csv) for the exact intervals. Times start at the beginning of the file. The end timestamp is the first sample after an event.
3. Compare those measurements with what you wrote down. Notice whether a variation in timing affected the text.

With the optional [Dit Tape web tool](https://dit-tape.pages.dev/), open each clip, enter `CQ TEST` as the intended message and set 20 WPM. Leave Spacing blank. My test read 421, 331 and 241 ms, returning two words for the first two recordings and one for the third. Thresholding the tapered edges explains why an acoustic estimate can differ slightly from a file boundary. I built Dit Tape. The comparisons here work in its free version. A separate paid edition supports longer recordings and report export.

## Recreate and inspect

Run `python gaps.py` in a writable copy of this directory. Python 3.9 or newer is enough. This regenerates the WAVs and event table, then independently detects tone runs in the actual PCM samples. It checks the fourteen marks, thirteen internal gaps, and byte equality on both sides of the one changed interval. Each output is 16-bit mono PCM at 16 kHz with 4 ms raised-cosine attack and release ramps.

These are clean practice signals. A loud room, echo or a receiver filter can affect real measurements. No particular radio or third-party decoder is required. No on-air recording is included.

You may use, copy, adapt and share this example code, table and synthetic audio for teaching, testing and software development.
