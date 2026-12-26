"""(b) Letters and counts pulled apart with translate and split, multiplied by map."""
import os
from operator import mul

AZ = b"abcdefghijklmnopqrstuvwxyz"


def decode(data):
    letters = data.translate(None, b"0123456789\n").decode("ascii")
    counts = data.translate(bytes.maketrans(AZ, b" " * 26)).split()
    return ("".join(map(mul, letters, map(int, counts))) + "\n").encode("ascii")


def run(input_dir, output_dir):
    for name in os.listdir(input_dir):
        if name.endswith(".in"):
            with open(input_dir + "/" + name, "rb") as source:
                data = source.read()
            with open(output_dir + "/" + name[:-3] + ".out", "wb") as target:
                target.write(decode(data))


if __name__ == "__main__":
    run("/input", "/output")
