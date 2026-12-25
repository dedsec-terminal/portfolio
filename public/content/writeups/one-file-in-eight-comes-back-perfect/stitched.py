"""How often does joining surviving fragments of a CSV create rows that never existed?"""
import concurrent.futures as cf
import csv
import io
import random
import re

from survive import joined, kept

WORDS = "invoice clinic ledger harbour manifest carrier audit region tariff pallet vendor claim".split()
REC = re.compile(r"REC\d{7}\|[a-z ]+\|END")


def trial(seed, n=180_000):
    r = random.Random(seed)
    rows = [(str(i), f"REC{i:07d}|{' '.join(r.choice(WORDS) for _ in range(r.randint(3, 9)))}|END") for i in range(n)]
    buf = io.StringIO(newline="")
    csv.writer(buf).writerows(rows)
    data = buf.getvalue().encode()
    got = joined(data, kept(len(data), "partial")).decode()
    cells = (line.split(",") for line in got.split("\r\n"))
    good = [tuple(x) for x in cells if len(x) == 2 and x[0].isdigit() and REC.fullmatch(x[1])]
    truth = set(rows)
    return len(good), sum(g not in truth for g in good), len(kept(len(data), "partial")) - 1


if __name__ == "__main__":
    with cf.ProcessPoolExecutor(4) as ex:
        res = list(ex.map(trial, range(40)))
    clean, fake, joins = map(sum, zip(*res))
    per = sorted(f for _, f, _ in res)
    print(f"40 files, {joins} joins, {clean} clean-looking rows, {fake} false ({fake/clean:.2%})")
    print(f"false rows per file: min {per[0]}, median {per[20]}, max {per[-1]}; files with none: {per.count(0)}")
