"""The regex reference: the line split at its counts. Loading re is most of its cost."""
import os
import re


def decode(data):
    parts = re.split("([0-9]+)", data.decode("ascii")[:-1])
    return ("".join([c * int(k) for c, k in zip(parts[0::2], parts[1::2])]) + "\n").encode("ascii")


def run(input_dir, output_dir):
    for name in os.listdir(input_dir):
        if name.endswith(".in"):
            with open(input_dir + "/" + name, "rb") as source:
                data = source.read()
            with open(output_dir + "/" + name[:-3] + ".out", "wb") as target:
                target.write(decode(data))


if __name__ == "__main__":
    run("/input", "/output")
