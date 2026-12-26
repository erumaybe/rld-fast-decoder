"""Run-length decoder: /input/<id>.in (a3b2c1) -> /output/<id>.out (aaabbc).

A loop over the pairs makes several Python objects a pair. This program works on blocks
of the line instead, with calls that each cost about a nanosecond a byte: bytes.translate,
big-integer adds and shifts (one byte a lane), and strided slice assignment.

1. Give every input byte a class: its value and what stands around it.
2. Filter the classes into one code a pair: letter index * 9 + last digit - 1.
3. Lay each pair out in a row of slots, one slot a letter, spare slots 0; delete the 0s.
4. A count above nine leaves a mark in its row. The text is split at the marks and the
   rest of each long run goes in between. In a block where counts of 10 to 19 are common,
   ten more slots hold the ten instead.
"""
import os

AZ = b"abcdefghijklmnopqrstuvwxyz"
BLOCK = 16384  # bytes of input at a time: what is made of them fits the CPU's cache


def decode_short(data):
    """One step a byte: the quickest for a short line, which needs none of the tables."""
    out = []
    count = 0
    for byte in reversed(data):
        if byte > 57:
            out.append(b"%c" % byte * count)
            count = 0
            unit = 1
        elif byte > 47:
            count += (byte - 48) * unit
            unit *= 10
        else:
            out.append(b"\n")
            unit = 1
    return out[:0:-1] + out[:1]


def decode(data):
    """The decoded line and its LF, as a list of bytes, for a line of pairs and its LF."""
    if len(data) < 1500:
        return decode_short(data)
    from_bytes = int.from_bytes
    all_bytes = bytes(range(256))
    nines = all_bytes[0:234:9]  # letter index * 9
    less_one = b"\0" + all_bytes[:9]  # a digit less one, and 0 for 0
    full = b"\xff" * 10

    # A class: in the low six bits a digit's value (plus 10 if it is the first of its
    # count), 20 to 45 for a to z, or 46 for LF; 64 is added if the next byte is a letter
    # or LF, and to a letter itself; 128 is added if the next byte but one is.
    # So a last digit is 64 to 83, a tens digit 128 to 147, a digit above those 0 to 19,
    # a letter 212 to 237 if its count has one digit and 84 to 109 if it has more.
    to_class = bytes.maketrans(b"0123456789" + AZ + b"\n", all_bytes[:10] + all_bytes[84:111])
    letter_bits = from_bytes(b"\x40" * (BLOCK + 8), "little")

    # Tables for letters, last digits and tens digits, and what each filter leaves out.
    letter_code = bytes(84) + nines + bytes(102) + nines + bytes(18)
    not_letter = all_bytes[:84] + all_bytes[110:212] + all_bytes[238:]
    not_last = all_bytes[:64] + all_bytes[84:]
    last_code = bytes(64) + less_one + less_one + bytes(172)
    last_zero = bytes(64) + b"\xff" + bytes(191)
    last_mark = bytes(64) + b"\1" * 10 + bytes(182)
    single = all_bytes[64:84] + all_bytes[110:128] + all_bytes[148:]
    not_tens = all_bytes[:128] + all_bytes[148:]
    tens_code = bytes(138) + less_one + bytes(108)
    tens_big = bytes(128) + full + bytes(118)
    teen_full = bytes(139) + b"\xff" + bytes(116)
    teen_mark = bytes(128) + b"\1" * 10 + b"\0\0" + b"\1" * 8 + bytes(108)

    # slots: each table turns a code into its letter if the last digit fills that slot.
    slots = []
    table = bytearray(256)
    for k in range(8, -1, -1):
        table[k:234:9] = AZ
        slots.append(bytes(table))
    long_run = [AZ[i:i + 1] * k for i in range(26) for k in range(10, 100, 10)] + [b""] * 22

    out = []
    start = 0
    stop = len(data) - 1
    while start < stop:
        end = min(start + BLOCK, stop)
        while data[end] < 97 and end < stop:
            end += 1
        size = end - start + 1
        lanes = from_bytes((data[start:end] + b"\n").translate(to_class), "little")
        start = end
        near = lanes & letter_bits
        lanes += (near >> 8) + (near >> 15) + (near << 5) + (near << 3)
        classes = lanes.to_bytes(size + 1, "little")[:size]

        lasts = classes.translate(None, not_last)
        pairs = len(lasts)
        letters = from_bytes(classes.translate(letter_code, not_letter), "little")
        codes = letters + from_bytes(lasts.translate(last_code), "little")
        if b"\x40" in lasts:  # a last digit of 0 fills no slot: its code is 255
            codes |= from_bytes(lasts.translate(last_zero), "little")
        codes = codes.to_bytes(pairs, "little")

        teens = classes.count(b"\x8b") * 8 > pairs
        if teens:
            tens = classes.translate(None, all_bytes[:128] + all_bytes[148:212] + all_bytes[238:])
            rows = bytearray(20 * pairs)
            rows[0::20] = tens.translate(teen_mark)
            ten = from_bytes(letters.to_bytes(pairs, "little").translate(slots[8]), "little")
            ten = (ten & from_bytes(tens.translate(teen_full), "little")).to_bytes(pairs, "little")
            for k in range(10, 20):
                rows[k::20] = ten
        else:
            rows = bytearray(10 * pairs)
            rows[0::10] = lasts.translate(last_mark)
        k = 1
        for table in slots:
            rows[k::len(rows) // pairs] = codes.translate(table)
            k += 1
        text = bytes(rows.translate(None, b"\0"))

        multi = classes.translate(None, single)  # the pairs above nine, less last digits
        if multi:
            # A run code: letter index * 9 + tens digit - 1, or 255 for a count above 99.
            letters = multi.translate(None, not_letter)
            tens = multi.translate(None, not_tens)
            codes = from_bytes(letters.translate(letter_code), "little")
            codes += from_bytes(tens.translate(tens_code), "little")
            codes |= from_bytes(tens.translate(tens_big), "little")
            codes = codes.to_bytes(len(tens), "little")
            counts = []
            for digit in multi.translate(None, all_bytes[20:]):
                if digit > 9:
                    counts.append(digit - 10)
                else:
                    counts[-1] = counts[-1] * 10 + digit
            big_runs = []
            at = -1
            for count in counts:
                at = codes.find(b"\xff", at + 1)
                big_runs.append(b"%c" % (letters[at] + 13) * (count * 100 + tens[at] * 10 - 1280))
            if teens:
                codes = codes.translate(None, nines)
            runs = list(map(long_run.__getitem__, codes))
            at = -1
            for run in big_runs:
                at = codes.find(b"\xff", at + 1)
                runs[at] = run
            spliced = [b""] * (2 * len(runs) + 1)
            spliced[0::2] = text.split(b"\1")
            spliced[1::2] = runs
            text = b"".join(spliced)
        out.append(text)
    out.append(b"\n")
    return out


def run(input_dir, output_dir):
    """Decode each .in file of input_dir (the grader gives one) into output_dir."""
    for name in os.listdir(input_dir):
        if name.endswith(".in"):
            source = os.open(input_dir + "/" + name, os.O_RDONLY)
            data = b""
            while part := os.read(source, 1 << 20):
                data += part
            os.close(source)
            parts = decode(data)
            target = os.open(output_dir + "/" + name[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
            done = os.writev(target, parts)
            if done < sum(map(len, parts)):  # a short write: finish it plainly
                text = b"".join(parts)
                while done < len(text):
                    done += os.write(target, text[done:])
            os.close(target)


if __name__ == "__main__":
    run(os.environ.get("MAKEFUN_INPUT_DIR", "/input"), os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    os._exit(0)  # the answer is on file: skip taking the interpreter apart
