"""Correctness: the kit's public examples through run(), then seeded random lines.

python3.13 tests/check.py [kit/examples]
"""
import random
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import gen  # noqa: E402
import main  # noqa: E402


def examples(kit):
    for source in sorted((kit / "input").glob("*.in")):
        with tempfile.TemporaryDirectory() as root:
            box = Path(root)
            (box / "input").mkdir()
            (box / "output").mkdir()
            (box / "input" / source.name).write_bytes(source.read_bytes())
            main.run(str(box / "input"), str(box / "output"))
            assert [p.name for p in (box / "output").iterdir()] == [source.stem + ".out"]
            got = (box / "output" / (source.stem + ".out")).read_bytes()
        want = (kit / "reference" / (source.stem + ".out")).read_bytes()
        print("PASS" if got == want else "FAIL", source.stem, len(got), "bytes")
        assert got == want


def test(pairs):
    assert b"".join(main.decode(gen.encode(pairs))) == gen.expected(pairs), pairs[:50]


def fuzz(seconds):
    rng = random.Random(7)
    tops = [1, 3, 9, 10, 13, 19, 20, 99, 100, 101, 999, 1000]
    block = main.BLOCK
    end = time.time() + seconds
    lines = 0
    while time.time() < end:
        main.BLOCK = rng.choice([1, 2, 7, 64, 1000, block, block])
        top = rng.sample(tops, rng.randint(1, 4))
        n = rng.choice([1, 2, 30, 700, 1500, 9000])
        az = rng.choice([gen.AZ, "az", "z", "abc"])
        pairs = [(rng.choice(az), rng.randint(1, rng.choice(top))) for _ in range(n)]
        if rng.random() < 0.3:
            pairs[rng.randrange(n)] = (rng.choice(az), rng.choice([9999, 10000, 100000, 909090, 1000000]))
        test(pairs)
        lines += 1
    main.BLOCK = block
    print("PASS", lines, "random lines")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        examples(Path(sys.argv[1]))
    for seed in range(1, 6):
        for pairs in gen.lines(seed).values():
            test(pairs)
    print("PASS 50 generated lines in the rules' shapes")
    for letter in gen.AZ:
        for lengths in (range(1, 1100), range(990, 2100, 10)):
            test([(letter, k) for k in lengths])
    print("PASS every letter with every count from 1 to 1,099")
    fuzz(20)
