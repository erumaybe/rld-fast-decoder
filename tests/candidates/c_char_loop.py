"""(c) A loop over the characters that builds each count digit by digit."""
import os


def decode(data):
    out = []
    add = out.append
    value = {str(i): i for i in range(10)}
    letter = ""
    count = 0
    for char in data.decode("ascii"):
        if char in value:
            count = count * 10 + value[char]
        else:
            add(letter * count)
            letter = char
            count = 0
    add("\n")
    return "".join(out).encode("ascii")


def run(input_dir, output_dir):
    for name in os.listdir(input_dir):
        if name.endswith(".in"):
            with open(input_dir + "/" + name, "rb") as source:
                data = source.read()
            with open(output_dir + "/" + name[:-3] + ".out", "wb") as target:
                target.write(decode(data))


if __name__ == "__main__":
    run("/input", "/output")
