"""What do ordinary file formats look like after partial and header-only survival?

Builds synthetic files from a fixed seed, applies the byte-survival model from
survive.py in memory, then asks real parsers what they can still read.
Writes only to the output folder given on the command line and to its own
temporary files, which it removes.
"""
import csv
import gzip
import io
import os
import random
import re
import sqlite3
import sys
import tempfile
import zipfile

import docx
import pypdf
from PIL import Image, ImageFile

from survive import joined, kept, placed, share, whole

R = random.Random(20261225)
WORDS = "invoice clinic ledger harbour manifest carrier audit region tariff pallet vendor claim".split()
REC = re.compile(rb"REC\d{7}\|[a-z ]+\|END")


TRUTH = set()


def record(i):
    body = " ".join(R.choice(WORDS) for _ in range(R.randint(3, 9)))
    return f"REC{i:07d}|{body}|END"


def make_csv(n):
    buf = io.StringIO(newline="")
    w = csv.writer(buf)
    w.writerow(["row", "record"])
    for i in range(n):
        w.writerow([i, record(i)])
    return buf.getvalue().encode()


def make_sqlite(n):
    fd, p = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    db = sqlite3.connect(p)
    db.execute("pragma page_size=4096")
    db.execute("create table ledger(id integer primary key, record text)")
    db.executemany("insert into ledger values(?,?)", ((i, record(i)) for i in range(n)))
    db.commit()
    db.close()
    data = open(p, "rb").read()
    os.remove(p)
    return data


def make_docx(img):
    d = docx.Document()
    for i in range(4000):
        d.add_paragraph(record(i))
    d.add_picture(io.BytesIO(img))
    b = io.BytesIO()
    d.save(b)
    return b.getvalue()


def make_zip(n):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
        for k in range(20):
            z.writestr(f"part{k:02d}.txt", "\n".join(record(k * n + i) for i in range(n)))
    return b.getvalue()


def make_photo():
    small = Image.frombytes("RGB", (240, 160), R.randbytes(240 * 160 * 3))
    b = io.BytesIO()
    small.resize((3600, 2400), Image.BICUBIC).save(b, "JPEG", quality=97)
    return b.getvalue()


def make_pdf(img):
    b = io.BytesIO()
    pages = [Image.open(io.BytesIO(img)).convert("RGB").rotate(k) for k in (0, 90, 180)]
    pages[0].save(b, "PDF", save_all=True, append_images=pages[1:], quality=95)
    return b.getvalue()


def opens(kind, data):
    """Return a short verdict from a real parser. Any exception counts as a failure."""
    try:
        if kind == "sqlite":
            fd, p = tempfile.mkstemp(suffix=".db")
            os.close(fd)
            open(p, "wb").write(data)
            db = sqlite3.connect(p)
            try:
                return f"ok, {db.execute('select count(record) from ledger').fetchone()[0]} rows"
            finally:
                db.close()
                os.remove(p)
        if kind == "docx":
            return f"ok, {len(docx.Document(io.BytesIO(data)).paragraphs)} paragraphs"
        if kind == "zip":
            with zipfile.ZipFile(io.BytesIO(data)) as z:
                bad = z.testzip()
                return "ok" if bad is None else f"damaged at {bad}"
        if kind == "gzip":
            return f"ok, {len(gzip.decompress(data))} bytes"
        if kind == "jpeg":
            Image.open(io.BytesIO(data)).load()
            return "ok"
        if kind == "pdf":
            return f"ok, {len(pypdf.PdfReader(io.BytesIO(data), strict=False).pages)} pages"
        if kind == "csv":
            rows = list(csv.reader(io.StringIO(data.decode("utf-8", "replace").replace("\x00", ""))))
            good = [tuple(r) for r in rows if len(r) == 2 and r[0].isdigit() and REC.fullmatch(r[1].encode())]
            fake = sum(int(r[1][3:10]) != int(r[0]) or r not in TRUTH for r in good)
            return f"reads, {len(good)} rows, {fake} false"
    except Exception as e:
        return f"fails: {type(e).__name__}"


if __name__ == "__main__":
    ImageFile.LOAD_TRUNCATED_IMAGES = False
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    photo = make_photo()
    text = make_csv(180_000)
    TRUTH.update(tuple(r) for r in csv.reader(io.StringIO(text.decode())))
    samples = {
        "csv": text,
        "sqlite": make_sqlite(150_000),
        "zip": make_zip(13_000),
        "gzip": gzip.compress(text),
        "docx": make_docx(photo),
        "jpeg": photo,
        "pdf": make_pdf(photo),
    }
    print(f"{'type':7}{'size':>12} {'mode':8}{'kept':>9} {'records':>16}  {'fragments joined':32}{'fragments at original offsets'}")
    for kind, data in samples.items():
        total = len(set(REC.findall(data)))
        base = opens(kind, data)
        assert base.startswith(("ok", "reads")), (kind, base)
        for mode in ("partial", "header"):
            rng = kept(len(data), mode)
            assert not whole(data, mode)
            j, p = joined(data, rng), placed(data, rng)
            found = len(set(REC.findall(p)))
            rec = f"{found}/{total}" if total else "-"
            print(f"{kind:7}{len(data):12,} {mode:8}{share(len(data), mode):9.3%} {rec:>16}  "
                  f"{opens(kind, j):32}{opens(kind, p)}")
