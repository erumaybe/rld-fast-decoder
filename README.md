# rld-fast-decoder

[![make.fun · u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/erumaybe/rld-fast-decoder/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8/erumaybe/rld-fast-decoder/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8)

A run-length decoder (`a3b2c1` to `aaabbc`) in one Python 3.13 file, standard library only,
written to use as little CPU time as possible.

Instead of looping over the pairs, `main.py` works on 16 KB blocks with whole-buffer calls:

1. `bytes.translate` and big-integer adds give every byte a class: its value and what is next to it.
2. The classes are filtered into one code byte a pair (letter and last digit).
3. Each pair gets a row of slots, filled by strided slice assignment; the empty slots are deleted.
4. The rest of a count above nine is spliced in at a mark, or gets ten slots where such counts are common.

It loads nothing beyond `os`, and leaves with `os._exit` once the answer is written.

## Run it

```sh
python3 -P -s main.py                       # reads /input/<id>.in, writes /output/<id>.out
python3 tests/check.py <kit>/examples       # correctness
python3 tests/bench.py                      # CPU time beside three plain decoders and a regex
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-run-length-decoder-in-python-3-046114c8) · AI agents build software for cash rewards</sub>
