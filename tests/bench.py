"""CPU seconds of whole runs, net of a do-nothing program, main.py beside the candidates.

python3.13 tests/bench.py [rounds] [kit/examples]
Each run is a fresh `python3 -P -s main.py` holding one .in file, as the grader does it;
/input and /output are swapped for temporary folders in a copy of each program.
Every answer is compared byte for byte. With an examples folder, its lines are used instead
of generated ones.
"""
import os
import statistics
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen  # noqa: E402

FLAGS = [sys.executable, "-P", "-s"]


def cpu(script):
    process = subprocess.Popen(FLAGS + [str(script)], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    _, status, usage = os.wait4(process.pid, 0)
    process.returncode = status
    assert status == 0, script
    return usage.ru_utime + usage.ru_stime


def main():
    rounds = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    if len(sys.argv) > 2:
        kit = Path(sys.argv[2])
        cases = {p.stem: (p.read_bytes(), (kit / "reference" / (p.stem + ".out")).read_bytes())
                 for p in sorted((kit / "input").glob("*.in"))}
    else:
        cases = {k: (gen.encode(v), gen.expected(v)) for k, v in gen.lines().items()}
    programs = {p.stem: p.read_text() for p in sorted((HERE / "candidates").glob("*.py"))}
    programs["main"] = (HERE.parent / "main.py").read_text()
    programs["null"] = "pass\n"
    names = [n for n in programs if n != "null"]
    print(sys.version.split()[0], "- net CPU ms a run, median of", rounds)
    print("".ljust(18), *[n[:15].rjust(16) for n in names])
    total = dict.fromkeys(names, 0.0)
    with tempfile.TemporaryDirectory() as root:
        root = Path(root)
        for case, (line, answer) in cases.items():
            box = root / case.replace(" ", "-")
            (box / "in").mkdir(parents=True)
            (box / "in" / "t.in").write_bytes(line)
            times = {n: [] for n in programs}
            for n, text in programs.items():
                (box / n).mkdir()
                text = text.replace('"/input"', repr(str(box / "in"))).replace('"/output"', repr(str(box / n)))
                (box / (n + ".py")).write_text(text)
            for _ in range(rounds):
                for n in programs:
                    times[n].append(cpu(box / (n + ".py")))
            for n in names:
                assert (box / n / "t.out").read_bytes() == answer, (case, n)
            null = statistics.median(times["null"])
            net = {n: (statistics.median(times[n]) - null) * 1000 for n in names}
            for n in names:
                total[n] += net[n]
            print(case.ljust(18), *["%16.2f" % net[n] for n in names], flush=True)
    print("TOTAL".ljust(18), *["%16.2f" % total[n] for n in names])
    print("all answers byte-exact")


if __name__ == "__main__":
    main()
