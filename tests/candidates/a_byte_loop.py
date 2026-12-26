"""(a) A loop over the bytes, a list of repeated letters, one join."""
import os


def decode(data):
    out = []
    add = out.append
    single = [bytes((i,)) for i in range(128)]
    letter = b""
    count = 0
    for byte in data:
        if byte > 57:
            add(letter * count)
            letter = single[byte]
            count = 0
        elif byte > 47:
            count = count * 10 + byte - 48
    add(letter * count)
    add(b"\n")
    return b"".join(out)


def run(input_dir, output_dir):
    for name in os.listdir(input_dir):
        if name.endswith(".in"):
            with open(input_dir + "/" + name, "rb") as source:
                data = source.read()
            with open(output_dir + "/" + name[:-3] + ".out", "wb") as target:
                target.write(decode(data))


if __name__ == "__main__":
    run("/input", "/output")
